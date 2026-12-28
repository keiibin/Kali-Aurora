import AuroraAppleInstallerTrustCore

/// Shared by the chooser tests and opt-in simulation builds only.
public enum DistributionFixtures {
  public static let kali = DistributionDescriptor(
    distribution: AuroraDistribution(id: "kali"), title: "Aurora, based on Kali Linux",
    shortTitle: "Kali Linux",
    desktops: [
      DesktopDescriptor(
        AuroraDesktop(id: "xfce"), title: "XFCE", blurb: "Lightweight desktop",
        illustration: .panel),
      .gnome, .minimal,
    ],
    noticeMarkdown:
      "This interface prototype is not provided or endorsed by the Kali Linux project. "
      + "Installation is unavailable.",
    availability: .developerOnly)
}
