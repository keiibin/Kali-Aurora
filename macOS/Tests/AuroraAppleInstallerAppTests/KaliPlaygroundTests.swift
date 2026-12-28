#if os(macOS)
  import AuroraAppleInstallerTrustCore
  import AuroraInstallerUXCore
  import XCTest
  @testable import AuroraAppleInstallerApp

  final class KaliPlaygroundTests: XCTestCase {
    private let kali = DistributionFixtures.kali

    func testLiveNeverOffersOrAcceptsKali() {
      let registered = DistributionRegistry.installable
      XCTAssertEqual(PlaygroundTargets.chooserTargets(registered, simulated: false), registered)
      XCTAssertNil(kali.distribution.descriptor)
      for desktop in kali.desktops {
        let selection = AuroraInstallationSelection(kali, desktop: desktop.desktop)
        XCTAssertFalse(PlaygroundTargets.permitsLive(selection))
        XCTAssertNil(PlaygroundTargets.displayTarget(for: selection, simulated: false))
        XCTAssertThrowsError(try selection.requireMatchingProfile(selection.profileID))
        XCTAssertThrowsError(
          try InstallerLaunchSelection(
            arguments: ["--profile", selection.profileID], allowsSelection: true,
            offered: registered + [kali],
            checkDescriptor: { _ in XCTFail("A fixture must never reach a release lookup") }))
      }
      for descriptor in registered {
        XCTAssertTrue(PlaygroundTargets.permitsLive(AuroraInstallationSelection(descriptor)))
      }
    }

    func testChooserRequiresOptInAndPreservesExistingTargets() {
      let registered = DistributionRegistry.installable
      let list = PlaygroundTargets.chooserTargets(registered, simulated: true)
      #if AURORA_PLAYGROUND
        XCTAssertEqual(list, registered + [kali])
        XCTAssertTrue(InstallerFlavour.aurora.offered(from: list).contains(kali))
        XCTAssertFalse(InstallerFlavour.omarchy.offered(from: list).contains(kali))
      #else
        XCTAssertEqual(list, registered)
        XCTAssertNil(PlaygroundTargets.displayTarget(for: .init(kali), simulated: true))
      #endif
    }

    #if AURORA_PLAYGROUND
      @MainActor
      func testSimulatedKaliReviewForEveryDesktop() async throws {
        var selection = AuroraInstallationSelection(.fedora)
        PlaygroundTargets.select(kali, in: &selection)
        XCTAssertEqual(selection.profileID, "kali-xfce")
        for desktop in kali.desktops {
          selection.desktop = desktop.desktop
          PlaygroundTargets.select(kali, in: &selection)
          let environment = InstallerSimulationEnvironment(scenario: .success, delay: .zero)
          let session = InstallerSession(environment: environment)
          let target = try XCTUnwrap(
            PlaygroundTargets.displayTarget(for: selection, simulated: session.isSimulation))
          XCTAssertEqual(target.desktop(selection.desktop)?.title, desktop.title)
          await session.inspect()
          await session.continueToPlan()
          session.continueToPlanReview()
          guard case .planReview = session.phase else {
            return XCTFail("Expected simulated review")
          }
          XCTAssertFalse(session.hasExecutionStarted)
          XCTAssertFalse(environment.hasApprovedPlan)
          guard session.isSimulation else { return XCTFail("Expected an in-memory session") }
          session.setAcknowledged(true)
          session.approve()
          session.presentInstallCredentials()
          let dummy = try MachineOwnerAuthorization(
            username: "simulation", password: Data("simulation-only".utf8))
          await session.submit(dummy)
          guard case .awaitingRecovery = session.phase else {
            return XCTFail("Simulated recovery handoff missing for \(selection.profileID)")
          }
          XCTAssertEqual(session.journal.checkpoints.count, 3)
          XCTAssertFalse(PlaygroundTargets.permitsLive(selection))
        }
        PlaygroundTargets.select(.debian, in: &selection)
        XCTAssertEqual(selection.profileID, "debian-minimal")
        XCTAssertTrue(PlaygroundTargets.permitsLive(selection))
      }
    #endif
  }
#endif
