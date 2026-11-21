import AppKit
import EkagraCore
import SwiftUI

// Nine looks for the same timer (design/themes.html). A theme is a set of colours, a surface
// (glass over the desktop, a solid slab, or the system's own glass), a numeral face and a timer style.
// Every theme has a light and a dark version; Midnight is always dark.

/// One theme, resolved for Light or Dark Mode.
struct Theme {
    enum Surface {
        /// Frosted glass over the desktop: blur, then a tint, then a white sheen.
        case glass(tint: Color, opacity: Double, sheen: Double)
        /// An opaque slab, top to bottom.
        case solid([Color])
        /// macOS's own glass (Liquid Glass on macOS 26, the popover material before that).
        case system
    }
    enum Chart { case dots, bars }
    enum Numerals { case system(Font.Weight), serif(Font.Weight), mono(Font.Weight), custom(String) }

    var id: ThemeID = .aurora
    var dark = true
    var timer: TimerStyle = .dots
    var surface: Surface = .solid([.black])

    var fg = Color.white
    var muted = Color.white.opacity(0.7)
    var dim = Color.white.opacity(0.45)
    var focus = Color(hex: 0xFF6A4A)
    var brk = Color(hex: 0x48B4DC)
    /// Switches and other controls; nil uses the focus colour.
    var control: Color?
    /// Unlit timer marks.
    var track = Color.white.opacity(0.15)
    /// The Ghatika bowl.
    var metal = Color.white

    var tile = Color.white.opacity(0.1)
    var tileA = Color.clear, tileB = Color.clear, tileC = Color.clear
    var blob = 0.0

    var rim = Color.white.opacity(0.3)
    var rimWidth: CGFloat = 1
    var rim2 = Color.white.opacity(0.16)
    /// The lit top edge of a card.
    var highlight = Color.clear
    var well = Color.black.opacity(0.2)
    var glass = Color.white.opacity(0.1)

    var buttonTop = Color.white, buttonBottom = Color.white, buttonFg = Color.black
    var buttonGlow = false
    var row = Color.white.opacity(0.14)
    var rowFg: Color?

    var glow = 0.0
    var shadow = 0.3
    /// A soft shadow under big numbers on bright glass.
    var numeralShadow: Color?
    /// Instrument's glowing numerals.
    var lume = false

    var radius: CGFloat = 38
    var tileRadius: CGFloat = 26
    var buttonRadius: CGFloat = 999
    var numerals: Numerals = .system(.medium)
    var numeralTracking: CGFloat = -0.04
    /// Tint over the blurred desktop behind the full-screen break.
    var veil = Color.black.opacity(0.3)
    var chart: Chart = .dots
    /// True when text is light, so system controls should use their dark look.
    var lightText = true

    var native: Bool { id == .appleGlass }
    var scheme: ColorScheme { lightText ? .dark : .light }
    var controlColor: Color { control ?? focus }
    var selectedFg: Color { rowFg ?? fg }
    func accent(_ isBreak: Bool) -> Color { isBreak ? brk : focus }

    func num(_ size: CGFloat) -> Font {
        switch numerals {
        case .system(let w): return .system(size: size, weight: w)
        case .serif(let w): return .system(size: size, weight: w, design: .serif)
        case .mono(let w): return .system(size: size, weight: w, design: .monospaced)
        case .custom(let name): return .custom(name, size: size)
        }
    }

    static func make(_ id: ThemeID, dark: Bool, timer: TimerStyle?) -> Theme {
        var t = Theme()
        t.id = id
        t.dark = id.pinnedDark || dark
        t.timer = timer ?? id.defaultTimer
        switch id {
        case .aurora: aurora(&t)
        case .appleGlass: appleGlass(&t)
        case .ghatika: ghatika(&t)
        case .usha: usha(&t)
        case .ink: ink(&t)
        case .midnight: midnight(&t)
        case .forest: forest(&t)
        case .instrument: instrument(&t)
        case .highContrast: highContrast(&t)
        }
        return t
    }

    // MARK: - The nine themes

    private static func w(_ a: Double) -> Color { .white.opacity(a) }
    private static func b(_ a: Double) -> Color { .black.opacity(a) }

    /// Frosted navy glass lit from inside; coral for focus, cyan for breaks. Light text in both modes.
    private static func aurora(_ t: inout Theme) {
        let d = t.dark
        t.surface = .glass(tint: Color(hex: 0x090F21), opacity: d ? 0.46 : 0.34, sheen: d ? 0.09 : 0.2)
        t.fg = Color(hex: 0xEEF3FB); t.muted = Color(hex: 0xDCE3F5, 0.74); t.dim = w(d ? 0.45 : 0.5)
        t.focus = Color(hex: 0xFF6A4A); t.brk = Color(hex: 0x48B4DC)
        t.track = w(d ? 0.13 : 0.18)
        t.tile = w(d ? 0.1 : 0.12); t.tileA = Color(hex: 0x48B4DC); t.tileB = Color(hex: 0xF0707A); t.tileC = Color(hex: 0xA397D6)
        t.blob = d ? 0.6 : 0.48
        t.rim = w(d ? 0.3 : 0.6); t.rim2 = w(d ? 0.16 : 0.36); t.highlight = w(d ? 0.2 : 0.45)
        t.well = d ? b(0.22) : w(0.08); t.glass = w(d ? 0.1 : 0.16)
        t.buttonTop = .white; t.buttonBottom = Color(hex: 0xDFE8F5); t.buttonFg = Color(hex: 0x0B1020); t.buttonGlow = true
        t.row = w(d ? 0.14 : 0.16)
        t.glow = d ? 0.36 : 0.3; t.shadow = d ? 0.5 : 0.3
        t.numeralShadow = d ? nil : Color(hex: 0x0A1230, 0.35)
        t.veil = Color(hex: 0x090F21, d ? 0.34 : 0.18)
        t.chart = .dots; t.lightText = true
    }

    /// macOS's own glass, your accent colour, SF Pro; system orange for focus and mint for breaks.
    private static func appleGlass(_ t: inout Theme) {
        let d = t.dark
        t.surface = .system
        t.fg = d ? w(0.88) : b(0.86); t.muted = d ? w(0.55) : b(0.5); t.dim = d ? w(0.38) : b(0.36)
        t.focus = Color(nsColor: .systemOrange); t.brk = Color(nsColor: .systemMint); t.control = .accentColor
        t.track = d ? w(0.12) : b(0.08)
        t.tile = d ? w(0.05) : b(0.04); t.blob = 0
        t.rim = d ? w(0.2) : w(0.75); t.rimWidth = 0.5; t.rim2 = d ? w(0.1) : b(0.08); t.highlight = d ? w(0.18) : w(0.9)
        t.well = t.tile; t.glass = d ? w(0.1) : b(0.06)
        t.buttonTop = .accentColor; t.buttonBottom = .accentColor; t.buttonFg = .white
        t.row = .accentColor; t.rowFg = .white
        t.glow = 0; t.shadow = d ? 0.45 : 0.2
        // Liquid Glass shapes: big continuous corners, capsule controls.
        t.radius = 30; t.tileRadius = 18
        t.numerals = .system(.light); t.numeralTracking = -0.02
        t.veil = d ? b(0.3) : w(0.15)
        t.chart = .bars; t.lightText = d
    }

    /// The Indian water clock: parchment and brass, or dark bronze and still water.
    private static func ghatika(_ t: inout Theme) {
        let d = t.dark
        t.surface = .solid(d ? [Color(hex: 0x211A13), Color(hex: 0x120E0A)] : [Color(hex: 0xF7F0E3), Color(hex: 0xEAD9BF)])
        t.fg = Color(hex: d ? 0xF2E4CA : 0x3A2A17); t.muted = Color(hex: d ? 0xB69C78 : 0x7D6448); t.dim = Color(hex: d ? 0x8A7558 : 0xA8916F)
        t.focus = Color(hex: d ? 0xE39A58 : 0xB5692A); t.brk = Color(hex: d ? 0x4FB3BD : 0x2C7D87); t.metal = Color(hex: d ? 0xCFAE78 : 0xB88A4A)
        t.track = d ? Color(hex: 0xCFAE78, 0.16) : Color(hex: 0x78501E, 0.18)
        t.tile = d ? Color(hex: 0xCFAE78, 0.06) : Color(hex: 0x78501E, 0.07)
        t.tileA = Color(hex: d ? 0xC08A45 : 0xE2B36B); t.tileB = Color(hex: d ? 0x2F8D96 : 0x6FB4BA); t.blob = d ? 0.4 : 0.35
        t.rim = Color(hex: 0xCFAE78, d ? 0.45 : 1); t.rim2 = d ? Color(hex: 0xCFAE78, 0.18) : Color(hex: 0x78501E, 0.18)
        t.highlight = d ? Color(hex: 0xFFE6BE, 0.1) : w(0.7)
        t.well = d ? b(0.25) : Color(hex: 0x78501E, 0.05); t.glass = d ? Color(hex: 0xCFAE78, 0.1) : Color(hex: 0x78501E, 0.08)
        if d { t.buttonTop = Color(hex: 0xECD09A); t.buttonBottom = Color(hex: 0xC9A466); t.buttonFg = Color(hex: 0x1D1712) }
        else { t.buttonTop = Color(hex: 0x3A2A17); t.buttonBottom = Color(hex: 0x3A2A17); t.buttonFg = Color(hex: 0xF7F0E3) }
        t.row = d ? Color(hex: 0xCFAE78, 0.14) : Color(hex: 0x78501E, 0.12)
        t.glow = 0.13; t.shadow = d ? 0.55 : 0.25
        t.radius = 24; t.tileRadius = 16; t.buttonRadius = 14
        t.numerals = .custom("Baskerville-SemiBold"); t.numeralTracking = -0.01
        t.veil = d ? Color(hex: 0x120E0A, 0.6) : Color(hex: 0xF7F0E3, 0.45)
        t.chart = .dots; t.lightText = d
    }

    /// Dawn: saffron and rose glass, or the hour before sunrise.
    private static func usha(_ t: inout Theme) {
        let d = t.dark
        t.surface = .glass(tint: Color(hex: d ? 0x2E1A36 : 0xFFD9C8), opacity: d ? 0.62 : 0.55, sheen: d ? 0.06 : 0.25)
        t.fg = Color(hex: d ? 0xFFEADF : 0x4A2318); t.muted = Color(hex: d ? 0xD2AA9B : 0x8A5646); t.dim = Color(hex: d ? 0x9C7C72 : 0xB98A78)
        t.focus = Color(hex: d ? 0xFF9A5A : 0xF06A2A); t.brk = Color(hex: d ? 0x9FB7FF : 0x6F8FD6)
        t.track = d ? Color(hex: 0xFFC8AA, 0.14) : Color(hex: 0xA05032, 0.18)
        t.tile = d ? w(0.07) : w(0.35); t.tileA = Color(hex: d ? 0xFF8A4C : 0xFFB15C); t.tileB = Color(hex: d ? 0xC3628E : 0xF58FA1); t.blob = 0.55
        t.rim = d ? Color(hex: 0xFFC8AA, 0.3) : w(0.7); t.rim2 = d ? Color(hex: 0xFFC8AA, 0.14) : Color(hex: 0xA05032, 0.16)
        t.highlight = d ? Color(hex: 0xFFDCC8, 0.15) : w(0.8)
        t.well = d ? b(0.2) : w(0.3); t.glass = d ? w(0.08) : w(0.4)
        if d { t.buttonTop = Color(hex: 0xFFB27A); t.buttonBottom = Color(hex: 0xFF8A52); t.buttonFg = Color(hex: 0x2A1220) }
        else { t.buttonTop = Color(hex: 0xF06A2A); t.buttonBottom = Color(hex: 0xF06A2A); t.buttonFg = .white }
        t.buttonGlow = true
        t.row = d ? w(0.1) : w(0.5)
        t.glow = d ? 0.32 : 0.25; t.shadow = d ? 0.5 : 0.22
        t.radius = 32; t.tileRadius = 20
        t.numerals = .serif(.medium); t.numeralTracking = -0.03
        t.veil = d ? Color(hex: 0x2E1A36, 0.45) : Color(hex: 0xFFD9C8, 0.3)
        t.chart = .bars; t.lightText = d
    }

    /// Paper and ink: no glow, no blur, only the numbers move.
    private static func ink(_ t: inout Theme) {
        let d = t.dark
        let paper = Color(hex: d ? 0x1C1C1B : 0xF5F3EF)
        t.surface = .solid([paper])
        t.fg = Color(hex: d ? 0xE9E6E0 : 0x1C1C1A); t.muted = Color(hex: d ? 0x9C988F : 0x6B6760); t.dim = Color(hex: d ? 0x6C6962 : 0xA29D94)
        t.focus = t.fg; t.brk = Color(hex: d ? 0x8FA6B8 : 0x55697A)
        t.track = Color(hex: d ? 0x363531 : 0xDDD8CF)
        t.tile = .clear; t.blob = 0
        t.rim = Color(hex: d ? 0x34332F : 0xD8D3CA); t.rim2 = Color(hex: d ? 0x2C2B28 : 0xE2DED6)
        t.well = .clear; t.glass = .clear
        t.buttonTop = t.fg; t.buttonBottom = t.fg; t.buttonFg = paper
        t.row = t.fg; t.rowFg = paper
        t.glow = 0; t.shadow = d ? 0.5 : 0.1
        t.radius = 10; t.tileRadius = 6; t.buttonRadius = 6
        t.numerals = .mono(.regular); t.numeralTracking = -0.05
        t.veil = paper.opacity(d ? 0.75 : 0.7)
        t.chart = .bars; t.lightText = d
    }

    /// True black, one quiet amber, thin numerals. Always dark.
    private static func midnight(_ t: inout Theme) {
        t.surface = .solid([.black])
        t.fg = w(0.8); t.muted = w(0.42); t.dim = w(0.3)
        t.focus = Color(hex: 0xE8A04C); t.brk = Color(hex: 0x6B9BD1)
        t.track = w(0.08); t.tile = Color(hex: 0x0B0B0C); t.blob = 0
        t.rim = w(0.1); t.rim2 = w(0.08)
        t.well = Color(hex: 0x0A0A0B); t.glass = w(0.05)
        t.buttonTop = w(0.1); t.buttonBottom = w(0.1); t.buttonFg = w(0.88)
        t.row = w(0.08)
        t.glow = 0.1; t.shadow = 0.6
        t.radius = 28; t.tileRadius = 16
        t.numerals = .system(.ultraLight); t.numeralTracking = -0.02
        t.veil = b(0.85)
        t.chart = .dots; t.lightText = true
    }

    /// Moss and mist glass.
    private static func forest(_ t: inout Theme) {
        let d = t.dark
        t.surface = .glass(tint: Color(hex: d ? 0x0F2218 : 0xDCEBD6), opacity: d ? 0.66 : 0.6, sheen: d ? 0.06 : 0.25)
        t.fg = Color(hex: d ? 0xE3EFE0 : 0x1D3223); t.muted = Color(hex: d ? 0x9FBAA6 : 0x52705D); t.dim = Color(hex: d ? 0x6E8A77 : 0x8AA394)
        t.focus = Color(hex: d ? 0x7CC58F : 0x3B8A55); t.brk = Color(hex: d ? 0x8CC4D4 : 0x4F95AA)
        t.track = d ? Color(hex: 0xB4E6BE, 0.12) : Color(hex: 0x285032, 0.15)
        t.tile = d ? w(0.06) : w(0.35); t.tileA = Color(hex: d ? 0x3E8A55 : 0x8CC084); t.tileB = Color(hex: d ? 0x4F95AA : 0xB8D6C9); t.blob = 0.55
        t.rim = d ? Color(hex: 0xB4E6BE, 0.22) : w(0.7); t.rim2 = d ? Color(hex: 0xB4E6BE, 0.12) : Color(hex: 0x285032, 0.14)
        t.highlight = d ? Color(hex: 0xC8FFD2, 0.1) : w(0.8)
        t.well = d ? b(0.2) : w(0.3); t.glass = d ? w(0.08) : w(0.4)
        if d { t.buttonTop = Color(hex: 0xCDEBD2); t.buttonBottom = Color(hex: 0xA5D3B0); t.buttonFg = Color(hex: 0x10241A) }
        else { t.buttonTop = Color(hex: 0x2C5C3B); t.buttonBottom = Color(hex: 0x2C5C3B); t.buttonFg = Color(hex: 0xEEF6EA) }
        t.row = d ? w(0.1) : w(0.5)
        t.glow = d ? 0.25 : 0.2; t.shadow = d ? 0.5 : 0.22
        t.radius = 32; t.tileRadius = 20
        t.numerals = .custom("Charter-Roman"); t.numeralTracking = -0.03
        t.veil = d ? Color(hex: 0x0F2218, 0.45) : Color(hex: 0xDCEBD6, 0.3)
        t.chart = .dots; t.lightText = d
    }

    /// Machined metal and glowing lume.
    private static func instrument(_ t: inout Theme) {
        let d = t.dark
        t.surface = .solid(d ? [Color(hex: 0x25282C), Color(hex: 0x15171A)] : [Color(hex: 0xECEEF1), Color(hex: 0xD4D8DD)])
        t.fg = Color(hex: d ? 0xDDE1E6 : 0x1F2328); t.muted = Color(hex: d ? 0x8A919A : 0x5F6670); t.dim = Color(hex: d ? 0x5B6169 : 0x8D949D)
        t.focus = Color(hex: d ? 0xFFB347 : 0xE5711F); t.brk = Color(hex: d ? 0x5EE0C8 : 0x16917F)
        t.track = d ? w(0.12) : b(0.16)
        t.tile = Color(hex: d ? 0x17191C : 0xDDE0E4); t.blob = 0
        t.rim = d ? w(0.1) : b(0.18); t.rim2 = d ? w(0.07) : b(0.1); t.highlight = d ? w(0.12) : w(0.9)
        t.well = d ? b(0.25) : b(0.04); t.glass = Color(hex: d ? 0x2C2F34 : 0xF4F5F7)
        if d { t.buttonTop = Color(hex: 0x3D4148); t.buttonBottom = Color(hex: 0x2A2D32); t.buttonFg = Color(hex: 0xF0F2F4) }
        else { t.buttonTop = Color(hex: 0xFDFDFE); t.buttonBottom = Color(hex: 0xDFE2E6); t.buttonFg = Color(hex: 0x1F2328) }
        t.row = d ? w(0.08) : b(0.08)
        t.glow = 0; t.shadow = d ? 0.6 : 0.22; t.lume = d
        t.radius = 18; t.tileRadius = 10; t.buttonRadius = 10
        t.numerals = .mono(.medium); t.numeralTracking = -0.04
        t.veil = d ? Color(hex: 0x15171A, 0.65) : Color(hex: 0xD4D8DD, 0.55)
        t.chart = .bars; t.lightText = d
    }

    /// Solid colour, thick edges, heavy type. No transparency.
    private static func highContrast(_ t: inout Theme) {
        let d = t.dark
        let ground: Color = d ? .black : .white
        t.surface = .solid([ground])
        t.fg = d ? .white : .black; t.muted = Color(hex: d ? 0xE6E6E6 : 0x1F1F1F); t.dim = Color(hex: d ? 0xA8A8A8 : 0x555555)
        t.focus = Color(hex: d ? 0xFF6B6B : 0xC00000); t.brk = Color(hex: d ? 0x7FB2FF : 0x0038B8)
        t.track = Color(hex: d ? 0x444444 : 0xD0D0D0)
        t.tile = ground; t.blob = 0
        t.rim = t.fg; t.rimWidth = 2; t.rim2 = t.fg
        t.well = ground; t.glass = ground
        t.buttonTop = t.fg; t.buttonBottom = t.fg; t.buttonFg = ground
        t.row = t.fg; t.rowFg = ground
        t.glow = 0; t.shadow = 0
        t.radius = 14; t.tileRadius = 8; t.buttonRadius = 8
        t.numerals = .system(.bold); t.numeralTracking = -0.02
        t.veil = ground.opacity(0.8)
        t.chart = .bars; t.lightText = d
    }
}

extension Color {
    init(hex: UInt32, _ opacity: Double = 1) {
        self.init(.sRGB, red: Double((hex >> 16) & 0xFF) / 255, green: Double((hex >> 8) & 0xFF) / 255,
                  blue: Double(hex & 0xFF) / 255, opacity: opacity)
    }
}

// MARK: - Which theme is in use

/// The theme choice, shared by every window. AppModel keeps it in step with the settings.
@MainActor
final class LookStore: ObservableObject {
    static let shared = LookStore()
    @Published private(set) var theme: ThemeID = .aurora
    @Published private(set) var appearance: AppearanceChoice = .system
    @Published private(set) var timer: TimerStyle?

    func update(from s: EkagraSettings) {
        if theme != s.theme { theme = s.theme }
        if appearance != s.appearance { appearance = s.appearance }
        if timer != s.timerStyle { timer = s.timerStyle }
    }

    /// The resolved mode, for AppKit code outside SwiftUI (window chrome, the break screen's blur).
    var isDark: Bool {
        let system = NSApp.effectiveAppearance.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua
        return appearance.isDark(systemDark: system, theme: theme)
    }

    var current: Theme { Theme.make(theme, dark: isDark, timer: timer) }
}

private struct ThemeKey: EnvironmentKey {
    static let defaultValue = Theme.make(.aurora, dark: true, timer: nil)
}

extension EnvironmentValues {
    var theme: Theme {
        get { self[ThemeKey.self] }
        set { self[ThemeKey.self] = newValue }
    }
}

/// Wrap every hosted root in this: it resolves the theme for the current appearance and
/// gives system controls (text fields, pickers) the matching light or dark look.
struct ThemeRoot<Content: View>: View {
    @ObservedObject private var look = LookStore.shared
    @Environment(\.colorScheme) private var system
    @ViewBuilder var content: Content

    var body: some View {
        let dark = look.appearance.isDark(systemDark: system == .dark, theme: look.theme)
        let t = Theme.make(look.theme, dark: dark, timer: look.timer)
        content
            .environment(\.theme, t)
            .environment(\.colorScheme, t.scheme)
            .tint(t.controlColor)
    }
}
