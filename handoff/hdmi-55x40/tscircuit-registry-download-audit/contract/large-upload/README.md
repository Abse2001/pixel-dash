# Supported large-artifact delivery contracts

Read-only public source audit. No credentials, API writes, upload attempts, private worker calls or browser actions. Sources pinned to registry-api `654d6b871aec220d67e3e61708ba68b8b784e714` and CLI `111f46df54ad50fca606dae88bb737acd28a50e0`; verified Git blob identities in source-receipt.json. Session API base requested by root: `https://registry-api.tscircuit.com`.

## Complete supported cloud build route

1. Normal owner-authorized `POST /package_builds/create` with `{package_release_id}` queues the build; this route checks ownership.
2. Registry worker run_user_code invokes `tscircuit build --ci --concurrency 4` (or bunx tscircuit equivalent). It transfers the release source files to the user-code job.
3. CLI loads project config and applyCiBuildOptions **before scanning entrypoints**. CI installs project dependencies first, then honors `buildCommand`; after a successful custom command it returns `handled:true` and the build action returns immediately. Thus `buildCommand:"bun restore-full.ts"` can restore SHA-checked saved native/artifacts into dist without rerouting/re-exporting them. Ignored or not-yet-existing native main entrypoint is not a normal entrypoint-scan blocker on this handled path. The script must supply complete real outputs; it does not get default site/preview generation after returning handled.
4. After successful user-code exit0/status completed, process_user_code_job_result iterates the actual output_file_manifests. It assigns build-specific R2 paths, creates signed PUT URLs, stores public static_url from configured public bucket, and requests the user-code service to upload output files directly to those signed destinations. This avoids sending the large artifact as a registry HTTP request body through the client upload route.
5. check_user_code_job_r2_upload polls status and finalizes completed or failed delivery. A successful script exit alone is insufficient: require upload completed, actual manifests, expected public package_file entries, real download bytes/hashes and final preview/download behavior.

No explicit per-output byte cap was found in these registry worker functions. This is **not a guarantee** that the user-code service, storage, DB text column, timeout or browser can accept50MB. Text outputs (including JSON) are also fetched into content_text by the worker; gzip/ZIP are treated as binary and transferred to storage. Installation can take longer than the restoration script's own2seconds. Retain source provenance and pin the actual CLI used in the cloud build.

Authoritative files: registry routes/package_builds/create.ts; routes/worker/package_releases/run_user_code.ts; process_user_code_job_result.ts; check_user_code_job_r2_upload.ts. CLI cli/build/register.ts lines318–325 and cli/build/build-ci.ts lines88–108; config schema supports buildCommand and prebuildCommand.

## Presigned client route exists, with a download-finalization limit

Owner-authorized `POST /package_files/create` accepts a small metadata body:

```json
{"package_release_id":"EXISTING_RELEASE_ID","file_path":"dist/circuit.json.gz","content_mimetype":"application/gzip","file_size_kb":12345,"generate_upload_url":true}
```

It checks ownership and requires an active or latest existing package_build, otherwise returns package_build_not_found. Its response contains package_file.upload_url. Official test create-r2-upload-url-presigned.test.ts demonstrates a raw PUT to the **returned** URL with appropriate content-type. Default signed lifetime is15minutes. Do not invent a destination, signature or credentials.

However, create sets r2_path but does not derive static_url. Without a real static_url, the download route returns501 r2_private_download_not_implemented, so upload success alone is not complete publication. The documented create schema accepts static_url, which must be an actual authorized publicly downloadable artifact location if supplied; no guessed public bucket address is justified by the audit. No owner-facing metadata-update/finalization route for filling static_url was found in package_files routes. Cloud output processing supplies it automatically and is the more complete supported route.

## Restore latest release during QA

`POST /package_releases/update` explicitly permits `{package_release_id,is_latest:true}`. Its transaction clears is_latest on other releases **within that same package**, then updates the selected release. Use the normal authorized helper with the independently verified0.9.4 release ID; verify response and actual release flags/latest lookup afterward. This audit made no mutation. Marking an incomplete candidate latest is separate from proving build/output completion.

## Registry preview remains a separate gate

After delivery, explicit `preview_file=dist/circuit.json.gz` uses the frontend's supported gzip loader. Registry get_preview_circuit_json still reads uncompressed content_text paths; a default uncompressed dist/circuit.json generated by cloud restoration can satisfy that path, subject to actual live size/runtime behavior. Full native identity does not prove the standard fabrication converter output matches the checked ZIP: compare its real downloaded Gerber/drill/BOM/CPL independently, including JLC rotations. Do not substitute dummy geometry or call the generated packet checked merely because the menu became enabled.
