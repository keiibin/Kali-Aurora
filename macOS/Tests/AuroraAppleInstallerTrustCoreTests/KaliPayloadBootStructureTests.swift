#if os(macOS)
  import Foundation
  import XCTest
  import RecoveryAccountCore
  @testable import AuroraAppleInstallerTrustCore

  final class KaliPayloadBootStructureTests: XCTestCase {
    func testActualKaliStage1Object() throws {
      guard let directory = ProcessInfo.processInfo.environment["KALI_BOOT_TEST_DIR"] else {
        throw XCTSkip("No local Kali payload")
      }

      let base = URL(fileURLWithPath: directory)
      let raw = try Data(contentsOf: base.appendingPathComponent("stage1.bin"))
      let macho = try Data(contentsOf: base.appendingPathComponent("stage1.macho"))

      let size = try XCTUnwrap(
        NativeBootChain.checkStage1Object(
          macho,
          raw: raw,
          path: AuraStage1Format.confinedStage2Path,
          windowMilliseconds: 0,
          executeWindow: true
        )
      )

      XCTAssertGreaterThan(size, 0)
      print("KALI_STAGE1_STRUCTURE_VALID")
      print("Expanded Stage 1 bytes:", size)
    }
  }
#endif
