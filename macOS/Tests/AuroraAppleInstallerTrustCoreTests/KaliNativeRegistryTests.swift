import XCTest
@testable import AuroraAppleInstallerTrustCore

final class KaliNativeRegistryTests: XCTestCase {
  func testKaliRegistryIsRestrictedToLocalDebugBuilds() {
    let kali = AuroraDistribution(id: "kali")

    #if DEBUG && AURORA_KALI_NATIVE_TEST && AURORA_LOCAL_PAYLOAD_TEST_BUILD
      let descriptor = DistributionRegistry.descriptor(for: kali)

      XCTAssertEqual(descriptor?.availability, .developerOnly)
      XCTAssertEqual(descriptor?.profileIDs, ["kali-xfce"])
      XCTAssertTrue(
        AuroraInstallationSelection.allProfileIDs.contains("kali-xfce"))
      XCTAssertEqual(
        DistributionRegistry.payloadLayout("kali-btrfs-v1")?.filesystem,
        "btrfs")
    #else
      XCTAssertNil(DistributionRegistry.descriptor(for: kali))
      XCTAssertFalse(
        AuroraInstallationSelection.allProfileIDs.contains("kali-xfce"))
    #endif
  }
}
