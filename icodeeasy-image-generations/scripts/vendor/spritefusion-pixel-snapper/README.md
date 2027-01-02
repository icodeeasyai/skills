# Sprite Fusion Pixel Snapper

Built from the [unmodified upstream Rust source](https://github.com/Hugo-Dz/spritefusion-pixel-snapper/tree/02f9315d73d3219274d17767b36d9a231a6b1f4b) with its checked-in Cargo.lock.
The JS file is the generated ES module loader. The browser distribution uses the .js suffix and the command line distribution uses .mjs.
The engine accepts PNG or JPEG bytes and returns a PNG through process_image.
See LICENSE.txt and THIRD_PARTY_NOTICES.txt for notices.

To rebuild with Rust 1.93.1 and wasm-bindgen-cli 0.2.105, run in the upstream checkout

```sh
git checkout 02f9315d73d3219274d17767b36d9a231a6b1f4b
rustup target add wasm32-unknown-unknown
export RUSTFLAGS="--remap-path-prefix=$HOME=/build --remap-path-prefix=$(pwd -P)=/src"
cargo build --release --lib --locked --target wasm32-unknown-unknown
wasm-bindgen --target web --out-dir pkg --no-typescript target/wasm32-unknown-unknown/release/spritefusion_pixel_snapper.wasm
```

Copy the two generated files from pkg together. Refresh dependency notices from the locked crates on upgrade.
