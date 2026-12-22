# Document-Based macOS Apps

**Purpose:** SwiftUI vs `NSDocument` decision, `UTType` rules, and the autosave / iCloud / package traps. API boilerplate is model-known.
**Read when:** Building a document-based Mac app (`macos` Recipe).

---

## 1. SwiftUI vs `NSDocument` Decision Table

| Requirement | Use |
|---|---|
| Standard open/save/autosave/Versions, single-window-per-document | `DocumentGroup` + `FileDocument`/`ReferenceFileDocument` |
| Value-type document (struct, `Codable`-friendly) | `FileDocument` |
| Reference-type document (class-based model, incremental edits, undo via mutation) | `ReferenceFileDocument` |
| Custom save panel (accessory views, format picker beyond `UTType` list) | `NSDocument` |
| Multiple windows onto the *same* document (e.g. two views of one spreadsheet) | `NSDocument` (`NSWindowController` fan-out) |
| Custom print/print-preview pipeline | `NSDocument` (`printOperation(withSettings:)`) |
| Custom versioning UI beyond the standard Versions browser | `NSDocument` (`NSDocumentController` overrides) |
| App also ships an iPad/iOS target sharing document logic | `FileDocument`/`ReferenceFileDocument` (portable) |

Default to `DocumentGroup`. Drop to `NSDocument` only when one of the middle rows is a hard requirement — see § 4.

---

## 2. `UTType` Declaration

- Declare owned formats in `UTExportedTypeDeclarations`; reference third-party formats through `UTImportedTypeDeclarations` with the existing identifier (e.g. `public.comma-separated-values-text`) instead of re-declaring them. Register the type in Swift with `UTType(exportedAs:)`.
- **Conformance chain matters**: `com.apple.package` for directory-backed formats, `public.data` for flat files, `public.json`/`public.plain-text` when the format *is* JSON/text (Quick Look, Spotlight and text-editor interop for free).
- `LSHandlerRank: Owner` in `CFBundleDocumentTypes` claims the format as this app's default handler.

---

## 3. `FileDocument` / `ReferenceFileDocument` (SwiftUI path)

- `FileDocument` for value types; `ReferenceFileDocument` when the model is a class with fine-grained mutation and per-field undo.
- When `readableContentTypes` covers several formats (legacy + current), branch decoding on `configuration.contentType`.
- `snapshot(contentType:)` separates what gets saved from what the user keeps editing; writing happens off the main actor, so the snapshot must not share mutable state with the live model.

---

## 4. Legacy `NSDocument` / `NSDocumentController`

- Reach for this path per § 1's decision table. Multiple windows per document: add `NSWindowController`s with `addWindowController(_:)` without replacing the first.
- Subclass `NSDocumentController` only for custom open-panel accessory views or recent-documents behavior, and instantiate the subclass once in `applicationWillFinishLaunching` — the singleton is resolved on first access.

---

## 5. Autosave-in-Place + Versions

- `DocumentGroup` documents autosave in place with no opt-out. For explicit-save semantics use `NSDocument` with `autosavesInPlace` overridden to `false`, and prompt on close only in that mode.
- `preservesVersions` opts `NSDocument` into the Versions browser.

---

## 6. Undo Integration

Use the document-scoped `UndoManager` (`@Environment(\.undoManager)`, or `self.undoManager` in `NSDocument`) and register the inverse operation in every mutating method.

---

## 8. iCloud Documents

- `DocumentGroup` + `FileDocument` work with the ubiquity container without code changes.
- **`NSFileCoordinator`/`NSFilePresenter`** are required whenever code reads/writes iCloud-backed files *outside* the document save pipeline (e.g. a background sync scan) — uncoordinated access risks torn reads.
- **Conflict resolution**: read `NSFileVersion.unresolvedConflictVersionsOfItem(at:)`; present the standard UI or pick a winner, then remove the others. Never silently overwrite without checking `isConflict`.

---

## 9. Package (Bundle) Document Formats

Back the document with `FileWrapper(directoryWithFileWrappers:)` and declare `com.apple.package` conformance — required for any bundle format the user should not manually open in Finder.

---

## 10. Untitled-Document Lifecycle

- An untitled document has no `fileURL` until first save; check `fileURL == nil` before any code path assumes an on-disk location.
- Do not suppress the "Untitled" / edited-dot indicator.

---

## Cross-References

- Drag & drop of files onto a document / Services import — `reference/drag-drop-services.md`
- Security-scoped bookmarks for documents outside the sandbox container — `reference/sandbox-entitlements.md`
- `DocumentGroup` scene composition and multi-window behavior — `reference/scenes.md`
- Undo across AppKit-hosted views inside a SwiftUI document — `reference/appkit-interop.md`
