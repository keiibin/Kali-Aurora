#if DEBUG
  import AuroraAppleInstallerTrustCore
  import AuroraInstallerUXCore
  import SwiftUI

  private struct BuildReport: Decodable {
    let packages: [String: String]
    let log: [String]
    let build: String

    static func load() -> Self? {
      guard let url = Bundle.main.url(forResource: "validation", withExtension: "json"),
        let data = try? Data(contentsOf: url)
      else { return nil }
      return try? JSONDecoder().decode(Self.self, from: data)
    }
  }

  @main
  struct KaliPreview: App {
    @State private var selection = AuroraInstallationSelection(DistributionFixtures.kali)
    @State private var reviewing = false
    @State private var host = "Inspecting simulated Mac…"
    private let report = BuildReport.load()
    private let simulator = InstallerSimulationEnvironment(scenario: .success)

    var body: some Scene {
      Window("Aurora Kali Linux ARM64 Beta 1 · Simulation", id: "kali-preview") {
        VStack(spacing: 0) {
          HStack {
            Label("Simulation only", systemImage: "desktopcomputer")
            if let count = report?.packages[selection.profileID] {
              Text("Packages verified · " + count).foregroundStyle(.secondary)
            }
            Spacer()
            Text(selection.profileID).monospaced()
          }
          .font(.headline)
          .padding()
          .background(.thinMaterial)
          Divider()
          if reviewing {
            ScrollView {
              VStack(alignment: .leading, spacing: 16) {
                Text("Aurora Kali Linux ARM64 Beta 1").font(.largeTitle.bold())
                Text(host).foregroundStyle(.secondary)
                Text(
                  descriptor.shortTitle + " · "
                    + (descriptor.desktop(selection.desktop)?.title ?? selection.desktop.rawValue)
                )
                .font(.title2)
                if let report, let count = report.packages[selection.profileID] {
                  GroupBox("Verified packages · " + count) {
                    VStack(alignment: .leading, spacing: 8) {
                      Text("Build log · " + report.build).font(.headline)
                      ForEach(report.log, id: \.self) { line in
                        Text(line).font(.system(.body, design: .monospaced))
                      }
                    }.frame(maxWidth: .infinity, alignment: .leading).padding(10)
                  }
                  Label(
                    "Only Minimal has a staging image. Package configuration and hardware tests are pending.",
                    systemImage: "exclamationmark.triangle"
                  )
                  .foregroundStyle(.orange)
                } else {
                  Text("No local validation report for this selection.")
                }
                Text("Simulation only. No installation or disk changes.")
                Button("Back to choices") { reviewing = false }
                  .keyboardShortcut(.cancelAction)
              }.frame(maxWidth: .infinity, alignment: .leading).padding(32)
            }
            .task {
              do {
                host = try await simulator.inspect().chipAndSpace
              } catch {
                host = "Simulation interrupted"
              }
            }
          } else {
            AuroraWelcomeView(
              selection: $selection,
              device: MacHeaderDisplay(
                name: "MacBook Air (simulated)", chip: "Apple M5", symbol: "laptopcomputer",
                powerButtonGuide: .notebook, deviceIdentifier: nil),
              distributions: [.debian, DistributionFixtures.kali],
              onContinue: { reviewing = true }
            )
            .environment(\.installerFlavour, Self.previewFlavour)
          }
        }
        .frame(minWidth: 800, minHeight: 650)
        .preferredColorScheme(.dark)
      }
      .defaultSize(width: 900, height: 760)
    }

    // Keep external installer links out of the simulated chooser.
    private static var previewFlavour: InstallerFlavour {
      let base = InstallerFlavour.aurora
      return InstallerFlavour(
        id: base.id, productName: "Aurora Kali Preview", logo: base.logo,
        logoSubdirectory: base.logoSubdirectory, palette: base.palette, tagline: base.tagline,
        website: base.website, sourceCode: base.sourceCode, credit: base.credit,
        aboutLinks: [], targetOrder: nil, alternates: nil,
        featuredTarget: nil, featuredNote: nil, steps: base.steps,
        stepBar: base.stepBar, stepBarStyle: base.stepBarStyle, showsChannels: false,
        allowsDeveloperMode: false, hiddenOptions: base.hiddenOptions,
        updateFeed: base.updateFeed, artwork: base.artwork)
    }

    private var descriptor: DistributionDescriptor {
      selection.distribution == .debian ? .debian : DistributionFixtures.kali
    }
  }
#endif
