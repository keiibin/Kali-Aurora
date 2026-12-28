#if AURORA_KALI_BETA
  import CryptoKit
  import XCTest
  @testable import AuroraAppleInstallerApp

  final class KaliArchiveTests: XCTestCase {
    func testTransportChecks() throws {
      let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
      try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: false)
      defer { try? FileManager.default.removeItem(at: folder) }
      for profile in ["xfce", "minimal", "gnome"] {
        let report = """
          {"profile":"kali-\(profile)","installedPackages":123,"scope":"userspace-only",
          "decision":"BLOCKED","installable":false,"bootTested":false}
          """
        var sums = ""
        for (name, contents) in [
          ("userspace.json", report), ("seeds.json", "{}"), ("userspace-only.tar", "fixture"),
        ] {
          let bytes = Data(contents.utf8)
          try bytes.write(to: folder.appendingPathComponent(name))
          let hash = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
          sums += "\(hash)  \(name)\n"
        }
        try Data(sums.utf8).write(to: folder.appendingPathComponent("SHA256SUMS"))
        XCTAssertEqual(try KaliArchive.check(folder, profile: profile), 123)
        XCTAssertThrowsError(try KaliArchive.check(folder, profile: "other"))
        try Data("changed".utf8).write(to: folder.appendingPathComponent("userspace-only.tar"))
        XCTAssertThrowsError(try KaliArchive.check(folder, profile: profile))
      }
    }
  }
#endif
