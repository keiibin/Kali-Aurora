#if AURORA_KALI_BETA
  import AppKit
  import CryptoKit
  import Foundation

  enum KaliBetaReview {
    static func check(_ folder: URL) throws -> Int {

      func openFile(_ name: String, limit: Int) throws -> FileHandle {
        let url = folder.appendingPathComponent(name)
        let info = try url.resourceValues(forKeys: [
          .isRegularFileKey, .isSymbolicLinkKey, .fileSizeKey,
        ])
        guard info.isRegularFile == true,
          info.isSymbolicLink != true,
          let size = info.fileSize,
          size > 0, size <= limit
        else { throw CocoaError(.fileReadCorruptFile) }
        return try FileHandle(forReadingFrom: url)
      }

      let review = try openFile("kali-review.json", limit: 1 << 20)
      defer { try? review.close() }
      let reviewData = try review.readToEnd() ?? Data()
      guard let record = try JSONSerialization.jsonObject(with: reviewData) as? [String: Any],
        record["schema"] as? Int == 1,
        let profile = record["installation_profile"] as? String,
        ["kali-minimal", "kali-xfce", "kali-gnome"].contains(profile),
        let release = record["release_id"] as? String,
        release.wholeMatch(of: /[A-Za-z0-9][A-Za-z0-9.-]{0,79}/) != nil
      else { throw CocoaError(.fileReadCorruptFile) }
      let names = [
        "\(profile)-\(release).zip", "installer-data-\(profile).json",
        "kali-review.json", "catalog.disabled.json",
      ]
      let manifest = try openFile("SHA256SUMS", limit: 4096)
      defer { try? manifest.close() }

      let lines = String(
        decoding: try manifest.readToEnd() ?? Data(),
        as: UTF8.self
      ).split(separator: "\n")

      guard lines.count == names.count
      else { throw CocoaError(.fileReadCorruptFile) }

      var documents = [String: Data]()
      var digests = [String: String]()
      var sizes = [String: Int]()

      for name in names {
        let isZIP = name.hasSuffix(".zip")
        let file = try openFile(
          name, limit: isZIP ? 32 << 30 : 1 << 20)
        defer { try? file.close() }

        var hash = SHA256()
        var data = Data()
        var size = 0

        while let chunk = try file.read(upToCount: 1 << 20),
          !chunk.isEmpty
        {
          hash.update(data: chunk)
          size += chunk.count
          if !isZIP { data.append(chunk) }
        }

        let digest = hash.finalize()
          .map { String(format: "%02x", $0) }.joined()

        guard lines.contains(where: { $0 == "\(digest)  \(name)" })
        else { throw CocoaError(.fileReadCorruptFile) }

        digests[name] = digest
        sizes[name] = size

        if !isZIP { documents[name] = data }
      }

      func object(_ name: String) throws -> [String: Any] {
        guard let data = documents[name],
          let result = try JSONSerialization.jsonObject(with: data)
            as? [String: Any]
        else { throw CocoaError(.fileReadCorruptFile) }
        return result
      }

      let catalog = try object("catalog.disabled.json")
      let metadata = try object(names[1])
      let delivery = record

      guard documents[names[2]] == reviewData, catalog["schemaVersion"] as? Int == 5,
        let models = catalog["models"] as? [[String: Any]],
        models.count == 1,
        models[0]["deviceIdentifier"] as? String == "apple,j813",
        models[0]["status"] as? String == "disabled",
        models[0]["installationProfile"] as? String == profile,
        models[0]["payloadDigest"] as? String
          == "sha256:" + (digests[names[0]] ?? ""),
        models[0]["metadataDigest"] as? String
          == "sha256:" + (digests[names[1]] ?? ""),
        let entries = metadata["os_list"] as? [[String: Any]],
        entries.count == 1, entries[0]["package"] as? String == names[0],
        entries[0]["installation_profile"] as? String == profile,
        entries[0]["layout_kind"] as? String == "kali-btrfs-v1",
        let stage1 = entries[0]["aurora_stage1"] as? [String: Any],
        let machines = stage1["qualified_machines"] as? [String: Any],
        machines.isEmpty,
        delivery["physical_qualification"] as? String == "pending",
        let artifacts = delivery["artifacts"] as? [String: [String: Any]],
        artifacts[names[0]]?["sha256"] as? String == digests[names[0]],
        artifacts[names[1]]?["sha256"] as? String == digests[names[1]],
        artifacts[names[0]]?["bytes"] as? Int == sizes[names[0]],
        artifacts[names[1]]?["bytes"] as? Int == sizes[names[1]],
        let zipSize = sizes[names[0]]
      else { throw CocoaError(.fileReadCorruptFile) }

      return zipSize
    }

    @MainActor static func choose() {
      let panel = NSOpenPanel()
      panel.canChooseDirectories = true
      panel.canChooseFiles = false
      panel.message = "Select a Kali Beta 2 review folder."

      guard panel.runModal() == .OK, let folder = panel.url else { return }

      Task {
        let alert = NSAlert()
        alert.messageText = "Kali ARM64"

        do {
          let size = try await Task.detached(priority: .utility) {
            try check(folder)
          }.value

          alert.informativeText = """
            Local payload integrity verified.
            Size: \(size / 1_048_576) MiB
            Target: MacBook Air M5 (J813)
            Status: experimental, installation disabled.

            Local checksums do not authenticate this payload.
            """
        } catch {
          alert.alertStyle = .warning
          alert.informativeText = """
            Payload verification failed.
            Check the archive, catalog and checksums.
            """
        }

        alert.runModal()
      }
    }
  }
#endif
