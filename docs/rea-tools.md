# REA MCP tools

Reference for the REA reverse-engineering MCP server configured in
`opencode.json` (`mcp.rea`: `npx -y rea-agents@6.8.0 mcp`). Every factory agent
may call these as `rea_<tool>` (or `tools.rea.<tool>()` in Code Mode); see the
"REA tools (MCP)" section of the README for setup, permission and workflow notes.

Tool names and descriptions come from `rea-agents@6.8.0` (`tools/list`). REA
tools return Evidence with stable IDs, confidence, authority, environment and
limitations; treat those fields as part of the answer.

## Session, evidence & unknowns

| Tool | What it does |
|---|---|
| `open_binary` | Open a local executable, application bundle, archive, JavaScript, source map, plist, or analysis database after validation. |
| `close_binary` | When the investigation is finished, drain earlier provider requests, optionally write a provider-neutral analysis snapshot atomically to the caller-supplied path, then... |
| `binary_session` | Report the active binary target or resource-only app root, provider and capability availability when applicable, client-feature, analysis, and server-identity status w... |
| `open_bundle_resources` | Open a local app bundle for read-only plist, Interface Builder, asset catalog, and keyed archive inspection without resolving or inventing its executable identity. |
| `get_navigation_context` | Return the selected document, current address, and containing/current procedure in one provider-neutral result. |
| `inspect_address_context` | Inspect one explicit reproducible address for its analyzed name, containing procedure, regular and inline comments, and matching bookmarks. |
| `get_evidence_bundle` | Return every retained Evidence record and residual unknown as a complete canonical bundle by default. |
| `export_evidence_bundle` | Atomically write the session's deterministic Evidence bundle to the requested local path. |
| `import_evidence_bundle` | Read the JSON bundle at the supplied local path, validate every Evidence ID and canonical manifest, then atomically merge it. |
| `list_unknowns` | List current residual-unknown heads in deterministic ID order, with optional exact status, severity, and domain filters. |
| `record_unknown` | Create one deterministic residual unknown and immutable mutation evidence. |
| `update_unknown` | Append one immutable full-state revision and mutation evidence. |
| `verify_unknown_resolution` | Revalidate the current residual-unknown head against live bundled evidence, exact authority/confidence/environment requirements, and revision integrity. |
| `inspect_analysis_settings` | Inspect REA's editable runtime admission sizes, deadlines and worker heaps, their bounds, launch values and application points. |
| `update_analysis_settings` | When REA names an adjustable limit, atomically set or reset its runtime default, then retry once work and cleanup have settled. |

## Binary analysis (Hopper / Ghidra / Rizin providers)

| Tool | What it does |
|---|---|
| `current_document` | Return the document currently selected by REA's Hopper bridge. |
| `current_address` | Return Hopper's current cursor address for the selected document. |
| `current_procedure` | Return the analyzed procedure containing Hopper's current cursor. |
| `goto_address` | Move Hopper's GUI cursor to a mapped address and return the observed cursor address. |
| `list_documents` | List provider program or document identities. |
| `list_names` | List every analyzed memory and external symbol as address/value pairs. |
| `list_procedures` | List every analyzed procedure as address/value pairs after provider analysis. |
| `list_segments` | List segments or memory blocks using exclusive end addresses. |
| `list_strings` | List every provider-reported string object or candidate, or filter to one address, as address/value pairs with encoding, terminator status, and byte length when availa... |
| `next_address` | Return the next analyzed object address after an explicit address or current cursor. |
| `prev_address` | Return the previous analyzed object start before an explicit address or current cursor. |
| `address_name` | Resolve the primary analyzed name at a code or data address. |
| `address_to_file_offset` | Map one provider-normalized virtual address to its original nonnegative file offset. |
| `comment` | Read the regular analysis comment at an address, defaulting to the current cursor. |
| `inline_comment` | Read the inline instruction comment at an address, defaulting to the current cursor. |
| `set_comment` | Write a regular analysis comment at a hexadecimal address and return whether readback matched. |
| `set_inline_comment` | Write an inline instruction comment at a hexadecimal address and return whether readback matched. |
| `set_address_name` | Assign an analyst name to one mapped hexadecimal address and report whether the native edit succeeded and exact readback matched. |
| `set_addresses_names` | Assign analyst names to multiple mapped addresses in one call and return per-address edit/readback success booleans. |
| `set_bookmark` | Create or update a bookmark at a mapped hexadecimal address and report readback success. |
| `unset_bookmark` | Remove the bookmark at a mapped hexadecimal address and return whether it is absent. |
| `list_bookmarks` | List every bookmark in the selected Hopper document as address and name pairs; unnamed bookmarks retain a null name. |
| `search_bytes` | Find masked byte signatures in initialized analyzed memory. |
| `search_procedures` | Search every analyzed procedure name using literal matching by default or regex when requested. |
| `search_strings` | Search every provider-reported string object or candidate using literal matching by default or regex when requested. |
| `read_bytes` | Read analyzed bytes from one provider-normalized virtual address. |
| `read_function_instructions` | Return every raw instruction for one analyzed procedure. |
| `procedure_address` | Resolve an unambiguous procedure symbol name or provider-normalized address to its canonical entry address. |
| `procedure_assembly` | Return assembly for one analyzed procedure identified by symbol or hexadecimal address. |
| `procedure_callees` | Return the provider's resolved direct callees for one procedure identified by symbol or address. |
| `procedure_callers` | Return the provider's resolved direct callers for one procedure identified by symbol or address. |
| `procedure_info` | Return provider metadata for one procedure identified by symbol or address: entrypoint, signature, locals, size, block count, and complete inclusive body ranges when o... |
| `procedure_pseudo_code` | Decompile one analyzed procedure by symbol name or provider-normalized address. |
| `procedure_references` | Return every raw incoming or outgoing reference edge for one procedure. |
| `xrefs` | Return analyzed references to a code or data address. |
| `find_xrefs_to_name` | Resolve an exact name against the bound provider's name inventory and return a resolved or unresolved result. |
| `resolve_containing_procedure` | Resolve an arbitrary address, including an interior instruction or exact external entry, to its provider-analyzed containing procedure. |
| `binary_overview` | Return the bound document and exhaustive procedure/string counts, plus every segment and segment_count when the provider supports segment enumeration. |
| `analyze_function` | Build a dossier for one native function identified by symbol or provider-returned address. |
| `annotate_native_function` | Atomically update one function name and/or entry comments, read them back, and return a refreshed complete function dossier. |
| `batch_decompile` | Decompile each explicit procedure symbol or address, with one provider read active per batch. |
| `decompile_all` | Write provider pseudocode for every analyzed function, or a filtered subset, into a caller-selected directory and return only a manifest. |
| `get_call_graph` | Resolve one symbol or address to its canonical procedure entry, then traverse the bound provider's caller or callee relationships until the reachable graph is exhausted. |
| `build_call_path` | Build every shortest direct-callee path inline from complete analyze_function Evidence records using exact canonical addresses. |
| `trace_call_path` | Resolve start and optional goal symbols or addresses to canonical procedure entries, then trace direct callers or callees until the graph is exhausted or the goal is r... |
| `trace_feature` | Trace the complete literal query, preserving spaces, through every matching string and procedure, their xrefs, and truthful containing-procedure resolution. |
| `trace_native_values` | Trace a bounded static dependency graph from one explicit native procedure. |
| `trace_native_ui_action` | Trace one unique compiled UI action, object ID, native symbol or exact function address through authored connections, encoded or symbolized Objective-C handlers, and b... |
| `inspect_native_api` | Analyze a native API boundary in one function identified by symbol or provider-returned address. |
| `inspect_native_instruction` | Inspect one exact code or data address: decoded bytes, mnemonic, ordered operand tokens, flow, outgoing instruction references and typed incoming references where avai... |
| `inspect_native_data_type` | Inspect one recovered type by exact database category path or defined typed data address. |
| `inspect_native_dispatch_metadata` | Inspect the bound provider's name inventory for Objective-C class/method symbols and Swift mangled symbols, returning at most max_records decoded names. |
| `inspect_native_exports` | Inspect one explicit local PE or ELF image's export table without executing it or opening an engine: PE export-directory names, ordinals, addresses and forwarders, or... |
| `inspect_native_load_image` | Verify the provider's loaded DOS MZ or explicitly selected COM image against its immutable target snapshot: complete original/modified source-byte digests, header/modu... |
| `resolve_native_call_targets` | Resolve one explicit static call site using typed provider call references. |
| `get_objc_classes` | Discover Objective-C class labels, optionally filtering by literal substring. |
| `get_objc_protocols` | Discover and deduplicate Objective-C and Swift protocol labels. |
| `analyze_swift_types` | Categorize analyzed Swift procedure names using their manglings or same-address Swift symbol aliases. |
| `demangle_swift` | Demangle an ordered list of single-line Swift symbols without requiring Hopper. |

## Static artifact formats

| Tool | What it does |
|---|---|
| `inspect_macho` | Inspect Mach-O slices, load commands, imports, exports, dependencies, build metadata, segments, sections, permissions, and exact command provenance without launching H... |
| `inspect_signature` | Inspect the selected Mach-O architecture's code-signing identity, hashes, authorities, designated requirement, entitlements and hardened-runtime state from a temporary... |
| `list_architectures` | List thin or universal Mach-O slices with offsets, sizes, alignment, explicit coverage, and native-tool provenance. |
| `inspect_plist` | Requires an open binary or bundle-resource session; use open_binary or open_bundle_resources first. |
| `inspect_artifact` | Inspect an active archive or application package, including Node.js SEA carriers, in one call. |
| `extract_artifact` | Extract regular files (including Node.js SEA scripts and assets) exposed by a supported active archive reader into a fresh temporary directory chosen by REA. A nested... |
| `inspect_keyed_archive` | Inspect one Foundation NSKeyedArchiver plist in the active app bundle as original object-table nodes, class descriptors, named roots, and UID edges. |
| `decode_interface_builder` | Decode compiled storyboard and nib archives inside the active Apple app bundle, including keyed property lists and NIBArchive object tables, into a bounded object, hie... |
| `inspect_asset_catalog` | Inspect compiled Assets.car metadata in an active Apple app bundle. |
| `trace_dylib_resolution` | Trace how dyld would resolve each Mach-O dylib load for the active Mach-O, or for every executable in the active .app bundle (the main app, XPC services, extensions, l... |
| `inspect_managed_artifact` | Inspect an explicit PE/CLI path, or the selected managed target, without loading or executing target code. |
| `inspect_managed_members` | Inspect PE/CLI metadata members, signatures, raw CIL hashes, decoded-instruction-tuple hashes, separately reported exception regions, call edges, field-access anchors,... |
| `inspect_managed_native_boundaries` | Inspect PE/CLI ModuleRef, ImplMap/PInvoke declarations, CLI native-header indicators, and non-IL method implementation flags without loading or executing target code. |
| `compare_managed_members` | Compare two authenticated inspect_managed_members Evidence records using unique-only tiers: exact declared type, name, and CIL/signature; exact declared type, name, an... |
| `verify_managed_native_boundaries` | Verify managed P/Invoke/native-boundary declarations against authenticated native export or function Evidence without executing managed code or translating managed met... |
| `import_managed_reconstruction` | Import decompiler-produced managed reconstruction against authenticated inspect_managed_members Evidence. |
| `project_managed_application_graph` | Project authenticated managed artifact, member, and native-boundary Evidence into the provider-neutral application graph without executing managed code, loading assemb... |
| `inspect_with_objdump` | Run caller-selected GNU objdump inspection against a local artifact, or request operation=architectures without a path to list BFD targets advertised by the installed... |
| `execute_rizin_command` | Execute one caller-selected Rizin command against a local artifact using the Rizin CLI profile that suppresses user settings and scripts while retaining plugins. |
| `inspect_pe_imports` | Inspect one explicit local PE32/PE32+ image's IMAGE_DIRECTORY_ENTRY_IMPORT and delay-load tables without executing it or opening a disassembler. |
| `inspect_pe_resources` | Inspect one explicit local PE32/PE32+ image's complete bounded type/name/language resource tree without executing it or opening a disassembler. |
| `inspect_pe_certificates` | Inspect one explicit local PE32/PE32+ image's IMAGE_DIRECTORY_ENTRY_SECURITY table without executing it, verifying signatures or opening a disassembler. |
| `inspect_pe_load_config` | Inspect PE32/PE32+ TLS callbacks and sized load configuration without executing the image. |
| `inspect_elf_notes` | Inspect one explicit local ELF32/ELF64 image's PT_NOTE program headers and SHT_NOTE sections without executing it or opening a disassembler. |
| `inspect_kernel_module` | Inspect one explicit local ELF32/ELF64 ET_REL Linux kernel module without executing it or opening a disassembler. |
| `inspect_devicetree` | Inspect an explicit local flattened devicetree blob (FDT v16/v17) without execution or external tools. |
| `inspect_go_binary` | Inspect embedded Go compiler version, main module, dependency/replacement versions and build settings in an explicit local ELF, PE or thin Mach-O image, or the slice o... |
| `inspect_rust_binary` | Inspect the cargo-auditable crate dependency list embedded in an explicit local ELF, PE or thin Mach-O image, or the slice of a universal Mach-O named by architecture... |
| `inspect_python_pyc` | Inspect one explicit local CPython 3.7–3.13 .pyc file with a supported 16-byte header without executing bytecode, invoking CPython or recovering source. |
| `inspect_erlang_beam` | Inspect one explicit local Erlang BEAM IFF container without executing bytecode or installing Erlang. |
| `inspect_wasm_artifact` | Validate an explicit local WASM artifact with caller-supplied WABT 1.0.42. |
| `compare_wasm_interfaces` | Compare typed core WASM import/export names, kinds and exact signatures from two authenticated inspect_wasm_artifact Evidence records. |
| `inspect_il2cpp_metadata` | Inspect local Unity IL2CPP metadata (24/27/29/31/39), optionally linking a caller-selected 64-bit little-endian Mach-O, PE or ELF binary. |
| `inspect_apk_signature` | Inspect declared v1/v2/v3/v3.1 APK signers, certificate fingerprints, algorithm IDs, content digests, SDK ranges, rotation lineage and source stamp without executing A... |
| `inspect_evm_interface` | Inspect explicit local flat EVM bytecode without target execution or chain/RPC access. |
| `inspect_sqlite_database` | Inspect an explicit local SQLite database snapshot and its existing sibling WAL without modifying source files or opening a native analysis provider. |
| `inspect_recorded_crash` | Inspect a supplied Linux ELF64 amd64 or AArch64 little-endian core without launching its target or attaching to any live PID. Returns all recorded segments, raw note o... |
| `inspect_byte_entropy` | Inspect Shannon byte entropy for one explicit local file offline, without execution, extraction or external tools. |
| `inspect_binary_layout` | Inspect an explicit local binary without launching it as a host process. |
| `inspect_model_artifact` | Inspect local GGUF v2/v3 or safetensors declarations by content, without loading models or executing code. |
| `inspect_gpu_code_objects` | Inspect static CUDA/HIP GPU code objects in local ELF/PE hosts, CUDA fatbins, CUBIN, PTX and Clang HIP bundles (CUDA LZ4/Zstd and CCOB v1/v2/v3 zlib/Zstd). |
| `inspect_desktop_application` | Inspect a local desktop application directory using bounded listings, file headers and selected metadata. |
| `inspect_apple_ips` | Inspect one explicit local Apple .ips crash report without executing a target, launching atos, or opening a disassembler. |
| `inspect_firmware_regions` | Inspect signature candidates in a local firmware file with Binwalk 3.1.x (verified with 3.1.0). |
| `extract_firmware` | Extract caller-selected firmware bytes with Unblob 26.6.x (verified with 26.6.4) into an absent output directory. |

## Native UI & dynamic debugging

| Tool | What it does |
|---|---|
| `observe_native_ui` | Observe an already-running native app by PID and window ID, bound to the active Mach-O target. |
| `capture_native_ui_scenario` | Run selected-element press, increment/decrement scroll, AXValue text entry and bounded wait steps in one exact native app window. |
| `observe_native_calls` | Launch the active Mach-O as an owned process under LLDB and record each entry into caller-selected functions or Objective-C methods: thread, module, symbol, load and f... |
| `list_frida_devices` | List Frida devices currently available to this host, optionally connecting to the caller-selected remote Frida endpoint. |
| `list_frida_processes` | List processes observed on a selected Frida device or caller-supplied remote endpoint. |
| `start_frida_session` | Attach Frida to one selected process or spawn one selected target. |
| `load_frida_script` | Load caller-supplied JavaScript into a Frida session. |
| `resume_frida_session` | Resume the process created by a paused Frida spawn session. |
| `unload_frida_script` | Unload one caller-selected Frida script from a live session. |
| `frida_session_status` | Read observed Frida session state on each call. |
| `close_frida_session` | Unload session scripts and attempt to detach REA's Frida session. |
| `instrument_with_frida` | Run one caller-authored Frida script against an explicitly selected process and detach when the observation window ends. |
| `list_cutter_sessions` | List live REA bridge sessions hosted by upstream Cutter instances, including observed document identity and bridge-directory security status. |
| `cutter_command` | Run one arbitrary Rizin command in a selected live Cutter session. |
| `start_gdb_session` | Start a BYO GDB process in MI3 mode when available, suppress startup files, and disable auto-loading. |
| `gdb_console` | Run one unrestricted GDB CLI command through MI interpreter-exec console and return raw MI, console, target, and log records inline with Evidence. |
| `gdb_session_status` | Return the observed lifecycle state and bounded recent MI records and process diagnostics for one persistent REA GDB session; truncation and invalid-UTF-8 fields repor... |
| `close_gdb_session` | Close the owned GDB process after verifying the inferior state. |
| `start_rizin_debug_session` | Start a persistent Rizin debugger session using `-N` to suppress user settings and scripts while retaining plugins, `-0` for NUL framing, and `-d` with an optional cal... |
| `rizin_debug_command` | Execute one unrestricted command in a persistent Rizin debugger session. |
| `rizin_debug_session_status` | Return observed lifecycle state and bounded recent NUL-framed output and process diagnostics for one Rizin debugger session; truncation fields report discarded data, a... |
| `close_rizin_debug_session` | Close the REA-owned Rizin debugger only after verifying no inferior remains or detaching one with a verified caller-selected TTY output sink. |

## Web, Electron & JavaScript

| Tool | What it does |
|---|---|
| `list_browser_targets` | List page targets exposed by the selected loopback Chrome DevTools Protocol endpoint. |
| `inspect_web_page` | Passively inspect one selected page target through CDP without evaluating JavaScript, navigating, clicking, closing, or mutating the page. |
| `observe_web_session` | Arm a CDP observation window of the requested duration while the user operates the page. |
| `observe_web_execution` | Instrument one selected CDP page for a finite, externally driven precise coverage window. |
| `inspect_web_event_listeners` | Inspect listeners registered directly on the first main-document CSS match in one selected CDP page. |
| `inspect_web_network_capture` | Explicit record_ordinals also decode retained protobuf/gRPC bodies whose declared content type is recognized. |
| `analyze_web_bundle` | Capture JavaScript source from one selected CDP page and statically derive a chunk graph, route and endpoint candidates, vendor fingerprints, page-declared WebMCP meta... |
| `discover_webmcp_tools` | Passively inventory every page-registered WebMCP tool and its complete structural input-schema summary using the experimental CDP WebMCP domain. |
| `export_web_scripts` | Export JavaScript bytes already retained in one local inspect_web_page or capture_browser_scenario JSON capture (normalized result or complete Evidence). |
| `compare_web_captures` | Compare passive web captures by providing before and after, each with the complete inspect_web_page normalized_result in inspection and an optional complete discover_w... |
| `capture_web_screenshot` | Capture the current visible viewport of one configured page as an inline, content-addressed PNG artifact. |
| `compare_web_screenshots` | Compare two self-verifying PNG screenshot artifacts with local pixel metrics. |
| `capture_browser_scenario` | Run a controlled browser scenario when passive observation cannot exercise the application. |
| `export_environment_bundle` | Write an agent environment bundle folder from capture Evidence (capture_browser_scenario, or HAR inspect_web_network_capture Evidence) into an absent absolute output_d... |
| `inspect_electron_fuses` | Inspect packaged Electron fuse bytes in one local macOS app bundle, Electron Framework binary, Windows PE executable, or Linux ELF executable. |
| `list_electron_targets` | List every Electron file:// page target from a selected loopback CDP endpoint. |
| `inspect_electron_page` | Passively inspect one Electron file page by supplying its loopback CDP endpoint and target ID. The provider rechecks that the target currently exists at that endpoint... |
| `capture_electron_scenario` | Use this for a provider-owned Electron run when passive CDP or Inspector observation cannot exercise application behavior. |
| `list_javascript_runtime_targets` | List every eligible Node/Electron V8 Inspector target from an explicit literal-loopback endpoint. |
| `observe_javascript_runtime` | Attach passively to one Node/Electron V8 Inspector target by supplying its loopback Inspector endpoint and target ID. The provider rechecks target presence and attacha... |
| `analyze_javascript_application` | Reconstruct one local ASAR or extracted JavaScript application as an inline application graph without executing it. |
| `reconcile_javascript_runtime` | Reconcile verified static JavaScript application graphs with existing passive web/Electron CDP, passive V8 Inspector, or provider-owned active Electron Evidence. |
| `trace_application_feature` | Trace a typed literal seed through every reachable part of an authenticated JavaScript Application Graph supplied as inline Evidence or exact same-session retained ref... |
| `trace_javascript_semantics` | Trace static JavaScript data-flow, direct call/return, and closure relations from inline application Evidence or an exact same-session retained reference. |
| `compare_application_versions` | Compare two authenticated JavaScript Application Graph versions supplied as inline Evidence or exact same-session retained references. |
| `compare_source_to_bundle` | Compare a cryptographically committed HistoricalSourceGraph supplied inline or as reference {kind:file,path:absolute-local-JSON-path} with authenticated JavaScript App... |
| `compare_javascript_export_shapes` | Compare static return shapes for one exact module/export selector on each authenticated JavaScript Application Graph supplied as inline Evidence or exact same-session... |
| `trace_web_module_imports` | Trace one exported website script's outgoing native ES imports/re-exports, using exact URL and optional selected import-map context. |
| `trace_web_source_location` | Trace one generated position in an exported website script through an explicitly paired local source map. |
| `inspect_analysis_view` | Use javascript-routes collections to query route patterns, source-linked occurrences, source status, unknowns or summary counts from retained JavaScript application or... |
| `recover_javascript_sources` | Recover readable modules from local UTF-8 JavaScript scripts/bundles into an absent directory, using caller-supplied Wakaru ^1.13.0 (verified with 1.14.0) on Linux x64. |

## Android, APK & ADB

| Tool | What it does |
|---|---|
| `inspect_adb_client` | Inspect the caller-selected adb client: resolved binary, version, and install path. |
| `list_adb_devices` | List attached devices exactly as `adb devices -l` reports them: serial, state, transport, model metadata, and an inferred emulator/physical kind with its evidence basis. |
| `inspect_adb_device` | Inspect one device's build identity through a fixed `getprop` whitelist: Android and SDK versions, security patch, fingerprint, product identity, CPU ABIs, and debugga... |
| `list_adb_packages` | List installed packages on one device with each base APK's device path, optionally scoped to third-party or system packages. |
| `pull_adb_package` | Pull one installed package's complete APK set (base plus every split, as `pm path` reports) from the device into a caller-selected output directory, creating a package... |
| `read_adb_logcat` | Read a bounded dump of the device log (`logcat -d -t`) for one buffer, optionally restricted to a process id. |
| `inspect_adb_package` | Inspect installed-package versions, install times, installer, user id, flags, and requested-permission count through read-only `dumpsys package`. Malformed numeric dec... |
| `pull_adb_file` | Pull one absolute device path (a database, shared-preferences XML, or any readable file) into a caller-selected output directory, digesting it with SHA-256. |
| `push_adb_file` | Push one local file to an absolute device path. |
| `capture_adb_screen` | Capture one frame of the device screen as a PNG (`screencap -p` through exec-out, no device-side file) into a caller-selected output directory, digesting it and report... |
| `list_adb_processes` | List running processes exactly as `ps -A` reports them: user, pid, ppid, rss, state, and name. |
| `list_adb_directory` | List the immediate children of one absolute device directory, including hidden entries: names, kinds, permissions, owner, group, sizes, dates, and symlink targets. |
| `list_adb_features` | List the device's declared hardware and software features (`pm list features`) for device fingerprinting. |
| `list_adb_services` | List the device's binder services with their interfaces (`service list`). |
| `inspect_adb_display` | Read physical and override size/density from `wm size` and `wm density`. Malformed numeric declarations are retained in numeric_issues with partial coverage; optional... |
| `inspect_adb_window` | Report the window manager's focus declarations with display context, original lines and explicit summary status. |
| `read_adb_setting` | Read one settings value (`settings get`) from the system, secure, or global namespace. |
| `collect_adb_bugreport` | Collect one device-generated bugreport archive (`adb bugreport`) into a caller-selected output directory, digesting the zip. |
| `resolve_adb_packages` | Find installed packages by case-insensitive substring of the package name (e.g. |
| `install_adb_package` | Install one local APK on the device (`adb install [-r]`), recording the APK's host digest and byte size. |
| `uninstall_adb_package` | Request package removal for user 0 (`adb shell pm uninstall --user 0`) without data retention. |
| `start_adb_app` | Start one installed app's resolved launcher activity with `am start -W -n`. A device-mutating tool for dynamic analysis. |
| `start_adb_activity` | Start an intent with `am start -W`: one action, optional data URI, optional explicit component, and up to 16 typed extras (string, boolean, int, long, float). |
| `stop_adb_app` | Force-stop every process of one package (`am force-stop`), ending a dynamic-analysis run. |
| `inspect_android_package` | Inspect a local APK's package, SDK and permission declarations, decoded manifest and class/resource counts, with a bounded static component projection. |
| `search_android_classes` | Search complete top-level decompiler class-name rows in an explicit local APK by case-sensitive substring. |
| `inspect_android_class` | Inspect one exact Android class's parsed methods, fields and inner classes, including synthetic members. |
| `inspect_android_method` | Decompile one Android method with smali fallback. |
| `trace_android_references` | Trace incoming static using nodes to an exact Android class or selected method overload. |
| `inspect_jeb_client` | Inspect the running JEB client serving MCP: engine version, GUI or headless mode, and startup time. |
| `open_jeb_project` | Open or create a JEB project from an artifact file or existing .jdb2 database on the engine host. |
| `list_jeb_units` | List project units by stable unit path and type, with optional wildcard filter, parent restriction, and pagination. |
| `decompile_jeb_item` | Decompile one type or method to engine pseudo-code using its decompiler (Dalvik, Java, or native). |
| `identify_flutter_build` | Identify a Flutter app's build facts by pure parsing: observed Dart snapshot hashes from lib/<abi>/libapp.so, per-ABI library digests, the engine library's GNU build-i... |
| `inspect_dart_aot` | Inspect one ABI's legacy split VM/isolate Dart AOT snapshot inside an APK (complete structural coverage: Dart 2.14 FullAOT kind 3). |
| `inspect_apktool_client` | Inspect the caller-selected apktool launcher: resolved command, selection source, and version. |
| `decode_android_resources` | Decode one local APK's resources with `apktool d --no-src` in a provider-owned workspace that is removed after projection: the readable AndroidManifest.xml, apktool.ym... |

## Network capture & signals

| Tool | What it does |
|---|---|
| `inspect_packet_capture` | Inspect caller-selected fields in an existing local packet capture with TShark 4.x. |
| `inspect_packet_fields` | Discover protocols or field names/types registered in the installed TShark 4.x. |
| `inspect_pcap_client` | Inspect the caller-selected tshark and capinfos binaries: selected commands, selection sources, and versions. |
| `inspect_pcap_capture` | Request detail summary for capture identity/counts, then page retained facts with inspect_analysis_view kind pcap. |
| `decode_signal_recording` | Decode an existing local logic/signal recording on Linux with sigrok-cli 0.7.2 and util-linux prlimit. |
| `inspect_signal_decoders` | Discover installed sigrok protocol decoders or inspect one decoder's channel/option help on Linux. |

## Comparison, process capture & reconstruction

| Tool | What it does |
|---|---|
| `capture_process_scenario` | Run one caller-selected command under a PTY and return process capture Evidence with residual unknowns. |
| `compare_process_captures` | Compare two compatible process capture observations across terminal, interaction, lifecycle, process, filesystem, command-shim, HTTP, and WebSocket evidence. |
| `compare_artifacts` | Compare complete artifact inventories by logical occurrence path, content identity, metadata, and graph relations. |
| `compare_functions` | Compare two explicit analyze_function Evidence records or exact retained session references across identity, exact provider text, calls, references, strings, and addre... |
| `match_native_functions` | Match two retained list_procedures inventories by unique exact reported symbols, then unique identical observed function bytes. |
| `find_changed_behavior` | Aggregate validated process, artifact, and function comparison Evidence. |
| `compare_bundles` | Compare two canonical Evidence bundles by exact record membership, explicit one-to-one observation pairs, and complete residual-unknown revision histories. |
| `correlate_static_and_runtime` | Evaluate every explicit caller-declared hypothesis between exact static comparison findings and runtime comparison dimensions. |
| `verify_reconstruction` | Verify a finite typed behavioral and structural specification against a canonical Evidence bundle. |
| `build_reconstruction_obligation_ledger` | Generate the complete deterministic ReconstructionObligationLedger from an authenticated Evidence bundle, reviewed obligations, and an explicit reconstruction manifest. |
| `evaluate_reconstruction_coverage` | Evaluate inline evidence-backed reconstruction coverage against one named boundary. |
| `project_android_application_graph` | Project authenticated APK inventory_artifact Evidence into an execution-free Android application inventory. |
| `project_apple_application_graph` | Project authenticated IPA, macOS .app directory, ZIP, or DMG inventory Evidence into an execution-free Apple application inventory. |
| `project_harmony_application_graph` | Project authenticated HarmonyOS HAP, HSP, or App Pack inventory Evidence into an execution-free application inventory. |


## Prompt recipes

Copy these into an OpenCode session in the repo root.

- **Triage a binary**:
  `/factory Use REA to inspect ./dist/my-app (rea_open_binary, rea_binary_overview,
  rea_list_procedures, rea_search_strings) and document its exported entry points,
  linked libraries and embedded strings. Close the provider when done.`
- **Audit an APK before release**:
  `/factory Audit app-release.apk with rea_inspect_android_package,
  rea_inspect_apk_signature and rea_inspect_android_package permissions; list
  dangerous permissions, SDK levels and any signing weaknesses.`
- **Map a web bundle's routes and endpoints**:
  `/factory Use rea_analyze_web_bundle on http://localhost:3000 and list route
  patterns, endpoint candidates and vendor fingerprints with evidence ids.`
- **Compare two builds**:
  `/factory Compare build-a/app and build-b/app with rea_compare_functions,
  rea_compare_artifacts and rea_find_changed_behavior, and summarize the real
  behavior changes.`
- **Inspect an Electron app**:
  `/factory Check the packaged Electron app with rea_inspect_electron_fuses,
  rea_inspect_desktop_application and rea_inspect_artifact; report fuses,
  ASAR contents and signing state.`

Reference the tools as `rea_<tool>`; the model calls them directly in normal
conversation.

## Troubleshooting

- **First call is slow or fails offline**: `npx -y rea-agents@6.8.0` downloads
  the package on first use. Run `npx -y rea-agents@6.8.0 mcp --help` once, or
  check network/proxy access, then rerun `opencode mcp list`.
- **`rea` not connected**: run `opencode mcp list`; check `npx` is on `PATH`
  and Node is installed. Remove `mcp.rea` and re-check if you do not need it.
- **A tool says an external binary is missing**: REA never installs helpers.
  Install the BYO helper or point REA at it with the env var (`REA_ADB_PATH`,
  `REA_APKTOOL_COMMAND`, `REA_TSHARK_COMMAND`, `REA_CAPINFOS_COMMAND`, ...), or
  use another tool that does not need it. The limitation is reported in the
  result.
- **"Unknown" / partial coverage**: REA keeps residual unknowns instead of
  guessing. Read `confidence`, `authority`, `limitations` and
  `relationship_coverage` before relying on a result; use `rea_list_unknowns`
  and `rea_verify_unknown_resolution` to track them.
- **Retained-reference errors**: references like "same-session retained
  Evidence" only resolve in the session that produced them. Export with
  `rea_export_evidence_bundle` and import with `rea_import_evidence_bundle` to
  move Evidence between sessions.
- **Output too large / truncated**: most tools have `detail`, paging or limit
  parameters; ask for `detail: "summary"` first. If REA names an adjustable
  limit, `rea_update_analysis_settings` can raise it for new work.
- **Long-running or hung dynamic session**: check status/close tools
  (`rea_frida_session_status`, `rea_close_frida_session`,
  `rea_gdb_session_status`, `rea_close_gdb_session`,
  `rea_rizin_debug_session_status`, `rea_close_rizin_debug_session`) and read
  the reported cleanup state before retrying.
- **Safety**: `rea_start_frida_session`, `rea_gdb_console`, debugger commands
  and ADB install/uninstall/start/stop tools act on live processes or devices
  with your user permissions. Use them only on targets you own.
