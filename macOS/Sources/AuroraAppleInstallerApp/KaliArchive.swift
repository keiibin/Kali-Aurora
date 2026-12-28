#if AURORA_KALI_BETA
  import AppKit
  import CryptoKit
  import Foundation

  enum KaliArchive {
    struct Report: Decodable {
      let profile: String
      let installedPackages: Int
      let installable: Bool
      let bootTested: Bool
      let decision: String
      let scope: String
    }

    static func check(_ folder: URL, profile: String) throws -> Int {
      func file(_ name: String, limit: Int) throws -> FileHandle {
        let url = folder.appendingPathComponent(name)
        let info = try url.resourceValues(forKeys: [
          .isRegularFileKey, .isSymbolicLinkKey, .fileSizeKey,
        ])
        guard info.isRegularFile == true, info.isSymbolicLink != true, let size = info.fileSize,
          size > 0, size <= limit
        else { throw CocoaError(.fileReadCorruptFile) }
        return try FileHandle(forReadingFrom: url)
      }
      let manifest = try file("SHA256SUMS", limit: 4096)
      defer { try? manifest.close() }
      let lines = String(decoding: try manifest.readToEnd() ?? Data(), as: UTF8.self).split(
        separator: "\n")
      guard lines.count == 3 else { throw CocoaError(.fileReadCorruptFile) }
      var report = Data()
      for name in ["userspace.json", "seeds.json", "userspace-only.tar"] {
        let handle = try file(name, limit: name.hasSuffix(".tar") ? 32 << 30 : 1 << 20)
        defer { try? handle.close() }
        var hash = SHA256()
        while let chunk = try handle.read(upToCount: 1 << 20), !chunk.isEmpty {
          hash.update(data: chunk)
          if name == "userspace.json" { report.append(chunk) }
        }
        let digest = hash.finalize().map { String(format: "%02x", $0) }.joined()
        guard lines.contains(where: { $0 == "\(digest)  \(name)" }) else {
          throw CocoaError(.fileReadCorruptFile)
        }
      }
      let result = try JSONDecoder().decode(Report.self, from: report)
      guard result.profile == "kali-" + profile, result.installedPackages > 0,
        result.scope == "userspace-only", result.decision == "BLOCKED",
        !result.installable, !result.bootTested
      else { throw CocoaError(.fileReadCorruptFile) }
      return result.installedPackages
    }

    @MainActor static func choose(_ profile: String) {
      let panel = NSOpenPanel()
      panel.canChooseDirectories = true
      panel.canChooseFiles = false
      panel.message = "Choose the Kali \(profile.uppercased()) build folder containing SHA256SUMS."
      guard panel.runModal() == .OK, let folder = panel.url else { return }
      Task {
        let alert = NSAlert()
        alert.messageText = "Kali Aurora Beta 2 · \(profile.uppercased())"
        do {
          let count = try await Task.detached(priority: .utility) {
            try check(folder, profile: profile)
          }.value
          alert.informativeText = """
            Local checksums match. Debian reports \(count) configured packages.
            These checksums do not authenticate the archive. Installation requires a validated boot payload and signed catalog.
            """
        } catch {
          alert.informativeText =
            "Cannot verify this profile. Check the folder, report and SHA256SUMS. Installation is unavailable."
        }
        alert.runModal()
      }
    }
  }
#endif
