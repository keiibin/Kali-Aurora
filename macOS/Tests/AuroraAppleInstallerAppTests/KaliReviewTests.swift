#if AURORA_KALI_BETA
  import CryptoKit
  import XCTest
  @testable import AuroraAppleInstallerApp

  final class KaliReviewTests: XCTestCase {
    func testDisabledReviews() throws {
      for profile in ["kali-minimal", "kali-xfce", "kali-gnome", "kali-other"] {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(
          UUID().uuidString)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: false)
        defer { try? FileManager.default.removeItem(at: folder) }
        let zip = profile + "-local-test.zip"
        let metadata = "installer-data-" + profile + ".json"
        func digest(_ data: Data) -> String {
          SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        }
        func json(_ object: [String: Any]) throws -> Data {
          try JSONSerialization.data(withJSONObject: object)
        }
        let payload = Data([1, 2, 3])
        let entry: [String: Any] = [
          "installation_profile": profile, "package": zip, "layout_kind": "kali-btrfs-v1",
          "aurora_stage1": ["qualified_machines": [String: String]()],
        ]
        let info = try json(["os_list": [entry]])
        let artifacts: [String: Any] = [
          zip: ["bytes": payload.count, "sha256": digest(payload)],
          metadata: ["bytes": info.count, "sha256": digest(info)],
        ]
        let review = try json([
          "schema": 1, "installation_profile": profile, "release_id": "local-test",
          "physical_qualification": "pending", "artifacts": artifacts,
        ])
        for status in ["disabled", "enabled"] {
          let model = [
            "installationProfile": profile, "status": status, "deviceIdentifier": "apple,j813",
            "payloadDigest": "sha256:" + digest(payload),
            "metadataDigest": "sha256:" + digest(info),
          ]
          let files = [
            zip: payload, metadata: info, "kali-review.json": review,
            "catalog.disabled.json": try json(["schemaVersion": 5, "models": [model]]),
          ]
          var sums = ""
          for (name, data) in files {
            try data.write(to: folder.appendingPathComponent(name))
            sums += digest(data) + "  " + name + "\n"
          }
          try Data(sums.utf8).write(to: folder.appendingPathComponent("SHA256SUMS"))
          if status == "disabled" && profile != "kali-other" {
            XCTAssertEqual(try KaliBetaReview.check(folder), 3)
          } else {
            XCTAssertThrowsError(try KaliBetaReview.check(folder))
          }
        }
      }
    }
  }
#endif
