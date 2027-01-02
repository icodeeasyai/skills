#!/usr/bin/env node
// Offline wrapper for the bundled Sprite Fusion Pixel Snapper WASM module.
import { spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { dirname, extname, resolve } from 'node:path'
import { parseArgs } from 'node:util'
import { initSync, process_image } from './vendor/spritefusion-pixel-snapper/spritefusion_pixel_snapper.mjs'

const usage = [
    'Usage: node pixel_snap.mjs INPUT OUTPUT.png [--colors 16] [--pixel-size 8]',
    'Use a local still PNG or JPEG and a new output PNG. WebP and EXIF JPEG use ImageMagick.',
    'Maximum 100 MiB, 3–10000 px per side, 18,000,000 pixels total. Use a smaller copy for 8K.',
    '--colors       Integer from 1 to 256 (default 16)',
    '--pixel-size   Grid spacing in source pixels, 1 to half the shorter side (default auto)',
].join('\n')

function checkDimensions(width, height) {
    if (Math.min(width, height) < 3 || Math.max(width, height) > 10000 || width * height > 18_000_000) {
        throw new Error('Image dimensions must be 3–10000 px per side and at most 18,000,000 pixels total. Use a smaller copy for 8K.')
    }
}

// Only these two formats need an optional local decoder. Keep paths and API
// credentials out of the child process and pin the input coder on stdin.
function toPng(bytes, format) {
    const limits = [
        '-limit', 'width', '10000', '-limit', 'height', '10000', '-limit', 'area', '18000000',
        '-limit', 'memory', '768MiB', '-limit', 'map', '0', '-limit', 'disk', '0',
        '-limit', 'list-length', '2', '-limit', 'thread', '1', '-limit', 'time', '15',
    ]
    function magick(args) {
        const result = spawnSync('magick', args, {
            input: bytes, timeout: 16000, maxBuffer: 100 * 1024 * 1024,
            env: { PATH: process.env.PATH, SystemRoot: process.env.SystemRoot },
        })
        if (result.status !== 0 || !result.stdout?.length) {
            throw new Error('WebP and JPEG with EXIF require ImageMagick (magick). Export a correctly oriented still PNG locally and retry.')
        }
        return result.stdout
    }
    const coder = format + ':-'
    const info = magick(['identify', ...limits, '-ping', '-format', '%w %h %n', coder]).toString()
    if (!/^\d+ \d+ 1$/.test(info)) throw new Error('Only single-frame images are supported.')
    const [width, height] = info.split(' ').map(Number)
    checkDimensions(width, height)
    return magick([...limits, coder, '-auto-orient', '-strip', '-depth', '8', 'png:-'])
}

// The upstream JPEG decoder drops EXIF rotation. Check headers through the
// start of scan, including metadata appearing after the frame dimensions.
function jpegSource(bytes) {
    let offset = 2
    let width, height
    let exif = false
    while (offset + 4 <= bytes.length && bytes[offset] === 0xff) {
        while (bytes[offset] === 0xff) offset++
        const marker = bytes[offset++]
        if (marker === 0xd9 || offset + 2 > bytes.length) break
        const length = bytes.readUInt16BE(offset)
        if (length < 2 || offset + length > bytes.length) break
        if (marker === 0xda && width && height) {
            checkDimensions(width, height)
            return { bytes: exif ? toPng(bytes, 'jpeg') : bytes, width, height }
        }
        if (marker === 0xe1 && length >= 8 && bytes.toString('latin1', offset + 2, offset + 8) === 'Exif\0\0') {
            exif = true
        }
        if (marker === 0xe2 && length >= 6 && bytes.toString('latin1', offset + 2, offset + 6) === 'MPF\0') {
            throw new Error('Multi-picture JPEG is unsupported. Export a single still PNG.')
        }
        if ([0xc0, 0xc1, 0xc2, 0xc3].includes(marker) && length >= 8) {
            width = bytes.readUInt16BE(offset + 5)
            height = bytes.readUInt16BE(offset + 3)
        }
        offset += length
    }
    throw new Error('Invalid or unsupported JPEG header.')
}

function prepareInput(bytes) {
    if (bytes[0] === 0xff && bytes[1] === 0xd8) return jpegSource(bytes)
    if (bytes.toString('latin1', 0, 4) === 'RIFF' && bytes.toString('latin1', 8, 12) === 'WEBP') {
        if (bytes.toString('latin1', 12, 16) === 'VP8X' && (bytes[20] & 2)) {
            throw new Error('Animated WebP is unsupported. Export a single still PNG.')
        }
        bytes = toPng(bytes, 'webp')
    }
    if (bytes.subarray(0, 8).equals(Buffer.from('89504e470d0a1a0a', 'hex'))) {
        if (bytes.length < 33 || bytes.toString('latin1', 12, 16) !== 'IHDR') {
            throw new Error('Invalid PNG header.')
        }
        for (let offset = 8; offset + 12 <= bytes.length; offset += bytes.readUInt32BE(offset) + 12) {
            const type = bytes.toString('latin1', offset + 4, offset + 8)
            if (type === 'acTL') throw new Error('APNG animation is unsupported. Use a still PNG or JPEG.')
            if (type === 'IDAT') break
        }
        const width = bytes.readUInt32BE(16)
        const height = bytes.readUInt32BE(20)
        checkDimensions(width, height)
        return { bytes, width, height }
    }
    throw new Error('Use a still PNG, JPEG or WebP. Convert other still formats locally before retrying.')
}

function main() {
    const { values, positionals } = parseArgs({
        allowPositionals: true,
        options: {
            colors: { type: 'string', default: '16' },
            'pixel-size': { type: 'string' },
            help: { type: 'boolean', short: 'h' },
        },
    })
    if (values.help) return console.log(usage)
    if (positionals.length !== 2) throw new Error(usage)
    const [input, output] = positionals
    if (positionals.some(path => /^[a-z][\w+.-]*:\/\//i.test(path))) {
        throw new Error('Use local file paths for the input and output.')
    }
    if (extname(output).toLowerCase() !== '.png') throw new Error('Output must end in .png.')
    if (existsSync(output)) throw new Error('Output already exists. Choose a new PNG file.')
    const colors = Number(values.colors)
    if (!/^\d+$/.test(values.colors) || colors < 1 || colors > 256) {
        throw new Error('--colors must be an integer from 1 to 256.')
    }

    const source = statSync(input)
    if (!source.isFile()) throw new Error('Input must be a local image file.')
    if (source.size > 100 * 1024 * 1024) throw new Error('Input exceeds 100 MiB.')
    const { bytes, width, height } = prepareInput(readFileSync(input))
    const size = values['pixel-size'] === undefined ? undefined : Number(values['pixel-size'])
    const maxSize = Math.min(width, height) / 2
    if (size !== undefined && (!Number.isFinite(size) || size < 1 || size > maxSize)) {
        throw new Error('--pixel-size must be between 1 and ' + maxSize + ' for this image.')
    }

    const wasm = new URL('./vendor/spritefusion-pixel-snapper/spritefusion_pixel_snapper_bg.wasm', import.meta.url)
    initSync({ module: readFileSync(wasm) })
    const png = process_image(bytes, colors, size)
    mkdirSync(dirname(output), { recursive: true })
    writeFileSync(output, png, { flag: 'wx' })
    console.log(resolve(output))
}

try {
    main()
} catch (error) {
    console.error('Pixel Snap:', error.message ?? String(error))
    process.exitCode = 1
}
