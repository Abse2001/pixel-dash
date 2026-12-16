# Lossless completed-MS build-cache retention

Resource work only: no board, firmware, final image or active SI output changed. Only this worker's disposable `/workspace/hdmi-release-build/output/build/linux-6.12.117` cache was touched. Three gzip/tar groups retain derived command-cache files, linked intermediates and copied source files that matched the pinned upstream Linux archive byte-for-byte. Every member was fully decompressed/read and SHA256-checked, then its still-current raw file hash checked again before unlinking. No .o/.a objects needed removal: the target was met while preserving useful objects, the whole tilcdc directory and explicit critical config/source/System.map/zImage/DTS paths.

Raw files removed occupied218,218,496 bytes; archives occupy51,310,592 bytes, giving166,907,904 bytes reclaimed before retention-manifest/metadata overhead. Filesystem free-space observations also include other agents' work and are not attributed entirely to this worker. `summary.json` gives exact per-group allocated/logical sizes and archive hashes. The full compressed manifest lists every path, original SHA/size/mode/nanosecond mtime and critical-before/after hashes.

The actual current MS107 verifier was executed after cleanup:107/107 PASS; its report SHA5474abccd1d17e02db90b2de6614e8ed1cf5bc7721b1e4a1f824e7ebf2c5c043 is byte-identical before/after. The tested compressed image remains7b9c315cdb1aeb5f2fa6b8fa3218053ae1d24833d0f48daeb34958d3db6b17eb. Critical ARM tilcdc object/source and linked symbol/config evidence are separately preserved in the MS-clock image packet. No physical boot is implied.

The three exact cache archives remain local in `/workspace/hdmi-ms107-cache-retention`; they are rebuild cache, not authoritative engineering inputs and are not copied into Git as a large build dump. Fresh builds still use the canonical committed build entrypoint and pinned full source archives. To inspect or restore this exact local cache, use:

```
python restore-cache.py --manifest cache-manifest.json.gz --archives /workspace/hdmi-ms107-cache-retention
python restore-cache.py --manifest cache-manifest.json.gz --archives /workspace/hdmi-ms107-cache-retention --restore
```

Without `--restore`, the helper verifies selected archive contents only. With it, it restores missing files at the recorded target, preserving exact bytes/mode/mtime. It refuses changed existing targets, symlinks/path escape and restoration that would leave less than2GiB free. Restore the cache before requesting a cached kernel rebuild; removed command/dependency/source files otherwise trigger rebuilds or missing-file errors. `--target` supports a separate destination and `--only` selected recorded paths. Restoring to a different build path can cause normal Kbuild recompilation because command caches encode paths.

Three representative files (command cache, linked ELF and copied source) were restored to an isolated control target, then SHA/mode/mtime-checked. A deliberately changed control file was refused before overwrite. Only those temporary duplicates were removed afterwards; verified archives remain. Full cache archive hashes and full-member verification were completed before any original raw removal.
