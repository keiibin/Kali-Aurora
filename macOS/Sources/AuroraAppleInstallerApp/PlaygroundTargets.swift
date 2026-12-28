import AuroraAppleInstallerTrustCore

#if AURORA_PLAYGROUND
  import PlaygroundFixtures
#endif

enum PlaygroundTargets {
  /// Extra chooser entries never enter the registry or launch profile parser.
  static func chooserTargets(
    _ offered: [DistributionDescriptor], simulated: Bool
  ) -> [DistributionDescriptor] {
    #if AURORA_PLAYGROUND
      if simulated { return offered + [DistributionFixtures.kali] }
    #endif
    return offered
  }

  static func displayTarget(
    for selection: AuroraInstallationSelection, simulated: Bool
  ) -> DistributionDescriptor? {
    #if AURORA_PLAYGROUND
      let kali = DistributionFixtures.kali
      if simulated, selection.distribution == kali.distribution,
        kali.desktop(selection.desktop) != nil
      {
        return kali
      }
    #endif
    return selection.distribution.descriptor
  }

  static func permitsLive(_ selection: AuroraInstallationSelection) -> Bool {
    selection.effectiveDesktop != nil
      && AuroraDistribution.installable.contains(selection.distribution)
  }

  static func select(
    _ descriptor: DistributionDescriptor, in selection: inout AuroraInstallationSelection
  ) {
    #if AURORA_PLAYGROUND
      if descriptor == DistributionFixtures.kali, selection.distribution != descriptor.distribution
      {
        selection = AuroraInstallationSelection(descriptor)
        return
      }
    #endif
    selection.select(descriptor)
  }
}
