#if DEBUG && AURORA_KALI_NATIVE_TEST && AURORA_LOCAL_PAYLOAD_TEST_BUILD
  extension DistributionDescriptor {
    public static let kaliNativeXFCE = DistributionDescriptor(
      distribution: AuroraDistribution(id: "kali"),
      title: "Aurora, based on Kali Linux",
      shortTitle: "Kali Linux",
      desktops: [
        DesktopDescriptor(
          AuroraDesktop(id: "xfce"),
          title: "XFCE",
          blurb: "Lightweight desktop",
          illustration: .panel)
      ],
      noticeMarkdown:
        "Experimental local build. Not provided or endorsed by the Kali Linux project. Physical compatibility is not yet validated.",
      payloadLayouts: [.init("kali-btrfs-v1", filesystem: "btrfs")],
      availability: .developerOnly,
      summary: "Experimental ARM64 XFCE",
      logo: "kali")
  }
#endif
