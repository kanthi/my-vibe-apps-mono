import AppKit
import EkagraCore
import SwiftUI

// Building blocks every surface uses. They take all colours, radii and fonts from the theme
// in the environment (see Theme.swift), so switching theme restyles everything at once.

// MARK: - Card

extension View {
    /// The theme's slab: glass, solid or system glass. `glow` lights it from inside.
    func themeCard(glow: Color, radius: CGFloat = 38, glowY: CGFloat = 0.58, shadow: Bool = true) -> some View {
        modifier(ThemeCard(glow: glow, radius: radius, glowY: glowY, shadow: shadow))
    }
}

struct ThemeCard: ViewModifier {
    var glow: Color
    var radius: CGFloat
    var glowY: CGFloat
    var shadow: Bool
    @Environment(\.theme) private var t
    @Environment(\.accessibilityReduceTransparency) private var reduce

    func body(content: Content) -> some View {
        let shape = RoundedRectangle(cornerRadius: min(radius, t.radius), style: .continuous)
        return styled(content, shape)
            .overlay(shape.strokeBorder(LinearGradient(colors: [t.highlight == .clear ? t.rim : t.highlight, t.rim, t.rim],
                                                       startPoint: .top, endPoint: .bottom), lineWidth: t.rimWidth))
            .shadow(color: .black.opacity(shadow ? t.shadow : 0), radius: 18, y: 10)
    }

    private var useSystemGlass: Bool {
        if case .system = t.surface { return !reduce }
        return false
    }

    @ViewBuilder private func styled(_ content: Content, _ shape: RoundedRectangle) -> some View {
        if useSystemGlass {
            if #available(macOS 26.0, *) {
                content.glassEffect(.regular, in: shape)
            } else {
                content.background { ZStack { BehindWindowBlur(dark: t.dark, material: .popover); glowLayer }.clipShape(shape) }
            }
        } else {
            content.background { ZStack { base; glowLayer }.clipShape(shape) }
        }
    }

    @ViewBuilder private var base: some View {
        switch t.surface {
        case .glass(let tint, let opacity, let sheen):
            if reduce {
                tint
            } else {
                BehindWindowBlur(dark: t.dark)
                tint.opacity(opacity)
                LinearGradient(colors: [.white.opacity(sheen), .white.opacity(sheen * 0.3), .white.opacity(sheen * 0.65)],
                               startPoint: .top, endPoint: .bottom)
            }
        case .solid(let colors):
            LinearGradient(colors: colors.count > 1 ? colors : [colors.first ?? .black, colors.first ?? .black],
                           startPoint: .top, endPoint: .bottom)
        case .system:
            // Only reached with Reduce Transparency on.
            t.dark ? Color(hex: 0x2A2A2E) : Color(hex: 0xF2F2F4)
        }
    }

    @ViewBuilder private var glowLayer: some View {
        if t.glow > 0 {
            EllipticalGradient(colors: [glow.opacity(t.glow), .clear], center: UnitPoint(x: 0.5, y: glowY),
                               startRadiusFraction: 0, endRadiusFraction: 0.42)
        }
    }
}

/// The desktop, blurred, behind a window or panel.
struct BehindWindowBlur: NSViewRepresentable {
    var dark: Bool
    var material: NSVisualEffectView.Material?
    func makeNSView(context: Context) -> NSVisualEffectView {
        let v = NSVisualEffectView()
        v.blendingMode = .behindWindow
        v.state = .active
        updateNSView(v, context: context)
        return v
    }
    func updateNSView(_ v: NSVisualEffectView, context: Context) {
        v.material = material ?? (dark ? .hudWindow : .fullScreenUI)
        v.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
    }
}

// MARK: - Numbers

extension View {
    /// The theme's treatment of big numbers: a soft shadow on bright glass, a lume glow on Instrument.
    func themeNumerals(_ accent: Color) -> some View { modifier(Numerals(accent: accent)) }
}

private struct Numerals: ViewModifier {
    var accent: Color
    @Environment(\.theme) private var t
    func body(content: Content) -> some View {
        content
            .shadow(color: t.numeralShadow ?? .clear, radius: 7, y: 1)
            .shadow(color: t.lume ? accent.opacity(0.6) : .clear, radius: 9)
    }
}

/// Minutes and seconds in the theme's numeral face, seconds dimmed.
struct ClockText: View {
    var seconds: TimeInterval
    var size: CGFloat
    var accent: Color
    var suffix: String?
    @Environment(\.theme) private var t
    var body: some View {
        var text = Num.clock(seconds, dim: t.dim)
        if let suffix { text = text + Text(suffix).font(.system(size: size * 0.45)).foregroundColor(t.dim) }
        return text
            .font(t.num(size)).tracking(size * t.numeralTracking).monospacedDigit()
            .foregroundStyle(t.fg).lineLimit(1)
            .themeNumerals(accent)
    }
}

enum Num {
    /// "18" bright, ":42" dim.
    static func clock(_ seconds: TimeInterval, dim: Color) -> Text {
        let c = HistoryMath.clock(seconds)
        let parts = c.split(separator: ":", maxSplits: 1)
        guard parts.count == 2 else { return Text(c) }
        return Text(parts[0]) + Text(":" + parts[1]).foregroundColor(dim)
    }

    /// "1h 40m" with the units dim, or "25 min".
    static func duration(minutes: Int, dim: Color) -> Text {
        if minutes >= 60 {
            return Text("\(minutes / 60)") + Text("h ").foregroundColor(dim)
                + Text(String(format: "%02d", minutes % 60)) + Text("m").foregroundColor(dim)
        }
        return Text("\(minutes)") + Text(" min").foregroundColor(dim)
    }

    static func value(_ v: String, unit: String, dim: Color) -> Text {
        Text(v) + Text(unit).foregroundColor(dim)
    }
}

// MARK: - Tiles

/// A tile lit by the theme's coloured light (none on the plain themes). `cool` uses the break colour.
struct FrostTile<Content: View>: View {
    var flip = false
    var cool = false
    @ViewBuilder var content: Content
    @Environment(\.theme) private var t

    var body: some View {
        let shape = RoundedRectangle(cornerRadius: t.tileRadius, style: .continuous)
        VStack(alignment: .leading, spacing: 0) { content }
            .padding(.horizontal, 14).padding(.top, 13).padding(.bottom, 12)
            .frame(maxWidth: .infinity, minHeight: t.native ? 92 : 108, maxHeight: 118, alignment: .topLeading)
            .background {
                ZStack {
                    t.tile
                    if t.blob > 0 {
                        blob(cool ? t.brk : t.tileA, x: flip ? 0.75 : 0.3, y: 0.3)
                        blob(cool ? t.tileA : t.tileB, x: flip ? 0.25 : 0.75, y: 0.82)
                        if t.tileC != .clear { blob(t.tileC, x: flip ? 0.7 : 0.4, y: 0.72) }
                    }
                }
                .clipShape(shape)
            }
            .overlay(shape.strokeBorder(t.rim2, lineWidth: t.id == .highContrast ? 2 : 1))
            .foregroundStyle(t.fg)
    }

    private func blob(_ c: Color, x: CGFloat, y: CGFloat) -> some View {
        EllipticalGradient(colors: [c.opacity(t.blob), .clear], center: UnitPoint(x: x, y: y),
                           startRadiusFraction: 0, endRadiusFraction: 0.62)
    }
}

/// Label at the top of a tile, value pinned to the bottom.
struct TileText: View {
    var key: String
    var value: Text
    var note: String?
    @Environment(\.theme) private var t
    var body: some View {
        Text(key).font(.system(size: 13)).foregroundStyle(t.muted)
        Spacer(minLength: 10)
        value.font(t.num(t.native ? 26 : 30)).tracking(-1).monospacedDigit().foregroundStyle(t.fg)
            .lineLimit(1).minimumScaleFactor(0.6)
        if let note { Text(note).font(.system(size: 12)).foregroundStyle(t.muted).padding(.top, 3).lineLimit(1) }
    }
}

// MARK: - Pill

struct Pill: View {
    var text: String
    var dot: Color?
    /// Positive shows a green ▲, negative a red ▼.
    var trend: Int?
    @Environment(\.theme) private var t

    var body: some View {
        let row = HStack(spacing: 8) {
            if let dot { Circle().fill(dot).frame(width: 7, height: 7).shadow(color: t.glow > 0 ? dot : .clear, radius: 4) }
            if let trend {
                Triangle().fill(trend >= 0 ? Color(hex: 0x35D07F) : t.focus)
                    .frame(width: 10, height: 7).rotationEffect(.degrees(trend >= 0 ? 0 : 180))
            }
            Text(text).font(.system(size: 13, weight: .medium)).monospacedDigit().lineLimit(1)
        }
        if t.native {
            row.foregroundStyle(t.muted)
        } else {
            row.foregroundStyle(t.fg.opacity(0.92))
                .padding(.horizontal, 14).padding(.vertical, 6)
                .background(t.glass, in: Capsule())
                .overlay(Capsule().strokeBorder(t.rim2, lineWidth: 1))
        }
    }
}

struct Triangle: Shape {
    func path(in r: CGRect) -> Path {
        Path { p in p.move(to: CGPoint(x: r.midX, y: r.minY)); p.addLine(to: CGPoint(x: r.maxX, y: r.maxY)); p.addLine(to: CGPoint(x: r.minX, y: r.maxY)); p.closeSubpath() }
    }
}

// MARK: - Buttons

struct ThemeButtonStyle: ButtonStyle {
    enum Kind { case primary(Color), glass }
    var kind: Kind
    var height: CGFloat = 44
    var fill = true
    @Environment(\.isEnabled) private var enabled
    @Environment(\.theme) private var t

    func makeBody(configuration: Configuration) -> some View {
        let h = t.native ? min(height, 32) : height
        let shape = RoundedRectangle(cornerRadius: min(t.buttonRadius, h / 2), style: .continuous)
        let primary: Bool, glow: Color
        switch kind {
        case .primary(let c): primary = true; glow = c
        case .glass: primary = false; glow = .clear
        }
        return configuration.label
            .font(.system(size: h < 40 ? 13 : 15, weight: t.id == .highContrast ? .bold : .medium))
            .lineLimit(1)
            .padding(.horizontal, fill ? 14 : 0)
            .frame(maxWidth: fill ? .infinity : nil)
            .frame(width: fill ? nil : h + 8, height: h)
            .foregroundStyle(primary ? t.buttonFg : t.fg)
            .background {
                if primary {
                    shape.fill(LinearGradient(colors: [t.buttonTop, t.buttonBottom], startPoint: .top, endPoint: .bottom))
                } else {
                    shape.fill(t.glass)
                    if configuration.isPressed { shape.fill(t.row) }
                }
            }
            .overlay(shape.strokeBorder(primary ? Color.white.opacity(t.buttonGlow ? 0.6 : 0) : t.rim2,
                                        lineWidth: t.id == .highContrast && !primary ? 2 : 1))
            .shadow(color: glow.opacity(primary && t.buttonGlow ? 0.5 : 0), radius: 13)
            .opacity(enabled ? (configuration.isPressed ? 0.82 : 1) : 0.45)
            .contentShape(shape)
    }
}

extension View {
    /// The theme's button. Apple Glass on macOS 26 uses the system's own Liquid Glass buttons.
    func themedButton(_ kind: ThemeButtonStyle.Kind, height: CGFloat = 44, fill: Bool = true) -> some View {
        modifier(ThemedButton(kind: kind, height: height, fill: fill))
    }
}

private struct ThemedButton: ViewModifier {
    var kind: ThemeButtonStyle.Kind
    var height: CGFloat
    var fill: Bool
    @Environment(\.theme) private var t

    func body(content: Content) -> some View {
        if t.native, #available(macOS 26.0, *) {
            switch kind {
            case .primary(let c):
                content.buttonStyle(.glassProminent).tint(c == t.brk ? t.brk : Color.accentColor)
                    .controlSize(.large).buttonBorderShape(.capsule)
            case .glass:
                content.buttonStyle(.glass).controlSize(.large).buttonBorderShape(.capsule)
            }
        } else {
            content.buttonStyle(ThemeButtonStyle(kind: kind, height: height, fill: fill))
        }
    }
}

extension ButtonStyle where Self == ThemeButtonStyle {
    static func themed(_ kind: ThemeButtonStyle.Kind, height: CGFloat = 44, fill: Bool = true) -> ThemeButtonStyle {
        ThemeButtonStyle(kind: kind, height: height, fill: fill)
    }
}

// MARK: - Controls for Settings

/// A switch in the theme's colours: the track lights when on.
struct ThemeSwitch: ToggleStyle {
    @Environment(\.theme) private var t
    func makeBody(configuration: Configuration) -> some View {
        HStack(spacing: 12) {
            configuration.label.frame(maxWidth: .infinity, alignment: .leading)
            Button { configuration.isOn.toggle() } label: {
                ZStack(alignment: configuration.isOn ? .trailing : .leading) {
                    Capsule().fill(configuration.isOn ? t.controlColor.opacity(t.glow > 0 ? 0.75 : 1) : t.track)
                        .overlay(Capsule().strokeBorder(t.rim2, lineWidth: 1))
                        .shadow(color: configuration.isOn && t.glow > 0 ? t.controlColor.opacity(0.5) : .clear, radius: 7)
                    Circle().fill(configuration.isOn && t.id == .highContrast ? t.selectedFg : .white)
                        .frame(width: 20, height: 20).shadow(color: .black.opacity(0.3), radius: 2, y: 1).padding(2)
                }
                .frame(width: 44, height: 26)
                .animation(.easeOut(duration: 0.15), value: configuration.isOn)
            }
            .buttonStyle(.plain)
            .accessibilityLabel(Text("On"))
            .accessibilityValue(Text(configuration.isOn ? "on" : "off"))
        }
    }
}

/// A segmented chip row: one option lit.
struct ChipPicker<T: Hashable>: View {
    @Binding var selection: T
    var options: [(T, String)]
    @Environment(\.theme) private var t
    var body: some View {
        HStack(spacing: 2) {
            ForEach(options.indices, id: \.self) { i in
                let (v, title) = options[i]
                Button { selection = v } label: {
                    Text(title).font(.system(size: 12, weight: .medium))
                        .padding(.horizontal, 11).padding(.vertical, 5)
                        .foregroundStyle(selection == v ? t.selectedFg : t.muted)
                        .background(selection == v ? t.row : .clear, in: Capsule())
                        .contentShape(Capsule())
                }
                .buttonStyle(.plain)
                .accessibilityAddTraits(selection == v ? .isSelected : [])
            }
        }
        .padding(3)
        .background(t.glass, in: Capsule())
        .overlay(Capsule().strokeBorder(t.rim2, lineWidth: 1))
    }
}

/// A slider drawn as dots, one per step. Click a dot to choose it; VoiceOver can adjust it.
struct DotStepper: View {
    @Binding var value: Int
    var range: ClosedRange<Int>
    var step: Int
    var unit: String
    @Environment(\.theme) private var t

    private var count: Int { (range.upperBound - range.lowerBound) / step + 1 }
    private var index: Int { (value - range.lowerBound) / step }

    var body: some View {
        HStack(spacing: 0) {
            ForEach(0..<count, id: \.self) { i in
                let cur = i == index
                Circle().fill(cur ? t.controlColor : (i < index ? t.fg.opacity(0.85) : t.track))
                    .frame(width: cur ? 11 : 7, height: cur ? 11 : 7)
                    .shadow(color: cur && t.glow > 0 ? t.controlColor : .clear, radius: 5)
                    .frame(width: 13, height: 22)
                    .contentShape(Rectangle())
                    .onTapGesture { value = range.lowerBound + i * step }
            }
            Num.value("\(value)", unit: " \(unit)", dim: t.dim)
                .font(.system(size: 14, weight: .medium)).monospacedDigit()
                .frame(minWidth: 66, alignment: .trailing)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityValue("\(value) \(unit)")
        .accessibilityAdjustableAction { dir in
            switch dir {
            case .increment: value = min(range.upperBound, value + step)
            case .decrement: value = max(range.lowerBound, value - step)
            default: break
            }
        }
    }
}

/// A row of discrete dots, e.g. the last ten seconds before a break.
struct DotCount: View {
    var total: Int
    var lit: Int
    var color: Color
    var size: CGFloat = 6
    @Environment(\.theme) private var t
    var body: some View {
        HStack(spacing: 0) {
            ForEach(0..<total, id: \.self) { i in
                Circle().fill(i < lit ? color.opacity(0.55 + 0.045 * Double(i)) : t.track)
                    .frame(width: size, height: size)
                    .shadow(color: i < lit && t.glow > 0 ? color.opacity(0.6) : .clear, radius: 3)
                if i < total - 1 { Spacer(minLength: 2) }
            }
        }
        .accessibilityHidden(true)
    }
}

/// Small uppercase heading over a group in Settings.
struct GroupHeading: View {
    var text: String
    @Environment(\.theme) private var t
    var body: some View {
        Text(text).font(.system(size: 11, weight: .semibold)).tracking(1.3).textCase(.uppercase)
            .foregroundStyle(t.muted).padding(.horizontal, 8).padding(.top, 6)
    }
}

/// A well that groups rows, like the system's grouped form but in the theme's materials.
struct Well<Content: View>: View {
    @ViewBuilder var content: Content
    @Environment(\.theme) private var t
    var body: some View {
        let shape = RoundedRectangle(cornerRadius: min(22, t.tileRadius + 6), style: .continuous)
        VStack(spacing: 0) { content }
            .background(t.well, in: shape)
            .overlay(shape.strokeBorder(t.rim2, lineWidth: t.id == .highContrast ? 2 : 1))
    }
}

struct WellRow<Content: View>: View {
    var divider = true
    @ViewBuilder var content: Content
    @Environment(\.theme) private var t
    var body: some View {
        VStack(spacing: 0) {
            if divider { Rectangle().fill(t.rim2).frame(height: 1) }
            content.padding(.horizontal, 16).padding(.vertical, 11)
        }
    }
}
