import EkagraCore
import SwiftUI

// The nine ways of drawing the time left. Each takes the fraction of the interval still to go
// (1 = just started, 0 = done) and draws with the theme's colours.

extension TimerStyle {
    /// Ring and dial put the clock inside the drawing; the others draw a strip under it.
    var overlays: Bool { self == .ring || self == .dial }

    var stripHeight: CGFloat {
        switch self {
        case .dots: return 92
        case .water: return 112
        case .sunrise: return 96
        case .bar: return 34
        case .quietDots: return 26
        case .leaves: return 84
        case .blocks: return 26
        case .ring, .dial: return 196
        }
    }

    /// A low strip version for the drop-down menu's header.
    var strip: TimerStyle {
        switch self {
        case .ring, .dial, .water, .sunrise: return .bar
        default: return self
        }
    }
}

/// The clock and the theme's drawing of the time left, laid out for the theme's timer style.
struct TimerBlock: View {
    var fraction: Double
    var accent: Color
    var seconds: TimeInterval
    var clockSize: CGFloat
    var scale: CGFloat = 1
    @Environment(\.theme) private var t

    var body: some View {
        if t.timer.overlays {
            ZStack {
                TimerGraphic(style: t.timer, fraction: fraction, accent: accent)
                    .frame(width: 196 * scale, height: 196 * scale)
                // The dial's marks reach further in than the ring, so its clock is smaller.
                ClockText(seconds: seconds, size: clockSize * (t.timer == .dial ? 0.5 : 0.72), accent: accent)
            }
        } else {
            VStack(spacing: 14) {
                ClockText(seconds: seconds, size: clockSize, accent: accent)
                TimerGraphic(style: t.timer, fraction: fraction, accent: accent)
                    .frame(height: t.timer.stripHeight * scale)
            }
        }
    }
}

struct TimerGraphic: View {
    var style: TimerStyle
    var fraction: Double
    var accent: Color
    var small = false
    @Environment(\.theme) private var t

    var body: some View {
        let draw = TimerDraw(t: t, accent: accent, f: min(1, max(0, fraction)), small: small)
        Canvas { ctx, size in draw.draw(style, &ctx, size) }
            .accessibilityHidden(true)
    }
}

struct TimerDraw {
    var t: Theme
    var accent: Color
    var f: Double
    var small: Bool

    func draw(_ s: TimerStyle, _ c: inout GraphicsContext, _ size: CGSize) {
        switch s {
        case .dots: dots(&c, size)
        case .ring: ring(&c, size)
        case .water: water(&c, size)
        case .sunrise: sunrise(&c, size)
        case .bar: bar(&c, size)
        case .quietDots: quietDots(&c, size)
        case .leaves: leaves(&c, size)
        case .dial: dial(&c, size)
        case .blocks: blocks(&c, size)
        }
    }

    private func circle(_ x: CGFloat, _ y: CGFloat, _ r: CGFloat) -> Path {
        Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2))
    }

    /// Draws `body` with a soft glow in the accent colour (skipped on themes without glow).
    private func glowing(_ c: inout GraphicsContext, radius: CGFloat = 4, _ body: (inout GraphicsContext) -> Void) {
        if t.glow > 0 || t.lume {
            c.drawLayer { l in
                l.addFilter(.shadow(color: accent.opacity(0.8), radius: radius))
                body(&l)
            }
        } else {
            body(&c)
        }
    }

    /// Stable texture so the field shimmers instead of looking printed.
    static func noise(_ c: Int, _ r: Int) -> Double {
        let x = sin(Double(c) * 12.9898 + Double(r) * 78.233) * 43758.5453
        return x - x.rounded(.down)
    }

    // Columns of dots: lit columns are the time left; the two at the edge glow.
    private func dots(_ c: inout GraphicsContext, _ size: CGSize) {
        let g: CGFloat = small ? 7 : 9, r: CGFloat = small ? 1.3 : 1.6
        let cols = max(1, Int((size.width - r * 2) / g) + 1), rows = max(1, Int((size.height - r * 2) / g) + 1)
        let ox = (size.width - CGFloat(cols - 1) * g) / 2, oy = (size.height - CGFloat(rows - 1) * g) / 2
        let edge = Int((Double(cols) * f).rounded())
        var rim = Path()
        for i in 0..<cols {
            for j in 0..<rows {
                let p = circle(ox + CGFloat(i) * g, oy + CGFloat(j) * g, r)
                if i < edge && i >= edge - 2 { rim.addPath(p); continue }
                let n = Self.noise(i, j)
                let fade = rows > 2 ? 0.55 + 0.45 * Double(j) / Double(rows - 1) : 1
                let color = i < edge ? t.fg.opacity(n > 0.12 ? 0.92 * fade : 0.3) : t.track.opacity(0.7 + 0.3 * n)
                c.fill(p, with: .color(color))
            }
        }
        glowing(&c) { $0.fill(rim, with: .color(accent)) }
    }

    // A ring like the system's timers: the arc is the time left.
    private func ring(_ c: inout GraphicsContext, _ size: CGSize) {
        let center = CGPoint(x: size.width / 2, y: size.height / 2)
        let r = min(size.width, size.height) / 2 - 8
        let lw = max(6, r * 0.075)
        c.stroke(Path { $0.addArc(center: center, radius: r, startAngle: .zero, endAngle: .degrees(360), clockwise: false) },
                 with: .color(t.track), style: StrokeStyle(lineWidth: lw))
        guard f > 0 else { return }
        let arc = Path { $0.addArc(center: center, radius: r, startAngle: .degrees(-90), endAngle: .degrees(-90 + 360 * f), clockwise: false) }
        glowing(&c, radius: 5) { $0.stroke(arc, with: .color(accent), style: StrokeStyle(lineWidth: lw, lineCap: .round)) }
    }

    // A 25-mark watch dial; the lit marks and arc are the time left.
    private func dial(_ c: inout GraphicsContext, _ size: CGSize) {
        let cx = size.width / 2, cy = size.height / 2 + 6, r = min(size.width, size.height) / 2 - 10
        let a0 = Double.pi * 0.75, sweep = Double.pi * 1.5, n = 25
        var lit = Path(), unlit = Path()
        for i in 0...n {
            let a = a0 + sweep * Double(i) / Double(n)
            let major = i % 5 == 0
            let r1 = r - (major ? 14 : 8)
            var p = Path()
            p.move(to: CGPoint(x: cx + cos(a) * r1, y: cy + sin(a) * r1))
            p.addLine(to: CGPoint(x: cx + cos(a) * r, y: cy + sin(a) * r))
            let stroked = p.strokedPath(StrokeStyle(lineWidth: major ? 2.4 : 1.4, lineCap: .round))
            if Double(i) / Double(n) <= f { lit.addPath(stroked) } else { unlit.addPath(stroked) }
        }
        c.fill(unlit, with: .color(t.track))
        let arc = Path { $0.addArc(center: CGPoint(x: cx, y: cy), radius: r - 22, startAngle: .radians(a0), endAngle: .radians(a0 + sweep * f), clockwise: false) }
        glowing(&c, radius: 5) {
            $0.fill(lit, with: .color(accent))
            if f > 0 { $0.stroke(arc, with: .color(accent), style: StrokeStyle(lineWidth: 3, lineCap: .round)) }
        }
    }

    // The ghatika bowl: it fills with water as the interval passes. 24 marks on the rim, one per minute of a ghatika.
    private func water(_ c: inout GraphicsContext, _ size: CGSize) {
        let w = size.width, h = size.height, cx = w / 2
        let bw = min(w * 0.62, 210), top: CGFloat = 14, depth = h - 30, e = 1 - f
        let bowl = Path(ellipseIn: CGRect(x: cx - bw / 2, y: top - depth, width: bw, height: depth * 2))
        let lower = Path(CGRect(x: 0, y: top, width: w, height: h))
        // the basin's surface behind the bowl
        c.stroke(Path { $0.move(to: CGPoint(x: 8, y: top + depth * 0.35)); $0.addLine(to: CGPoint(x: w - 8, y: top + depth * 0.35)) },
                 with: .color(t.track), lineWidth: 1)
        let level = top + depth * (1 - e)
        c.drawLayer { l in
            l.clip(to: lower)
            l.clip(to: bowl)
            l.fill(Path(CGRect(x: 0, y: level, width: w, height: h)),
                   with: .linearGradient(Gradient(colors: [t.brk.opacity(0.55), accent.opacity(0.55)]),
                                         startPoint: CGPoint(x: 0, y: level), endPoint: CGPoint(x: 0, y: top + depth)))
            l.stroke(Path { $0.move(to: CGPoint(x: 0, y: level)); $0.addLine(to: CGPoint(x: w, y: level)) }, with: .color(t.brk.opacity(0.9)), lineWidth: 1.2)
        }
        c.drawLayer { l in
            l.clip(to: lower)
            l.stroke(bowl, with: .color(t.metal), lineWidth: 2)
        }
        c.stroke(Path { $0.move(to: CGPoint(x: cx - bw / 2 - 4, y: top)); $0.addLine(to: CGPoint(x: cx + bw / 2 + 4, y: top)) },
                 with: .color(t.metal), lineWidth: 2)
        for i in 0...24 {
            let x = cx - bw / 2 + bw * CGFloat(i) / 24, major = i % 6 == 0
            let p = Path { $0.move(to: CGPoint(x: x, y: top - (major ? 7 : 4))); $0.addLine(to: CGPoint(x: x, y: top)) }
            c.stroke(p, with: .color(t.metal.opacity(Double(i) / 24 <= e ? 1 : 0.35)), lineWidth: major ? 1.6 : 1)
        }
        c.fill(circle(cx, top + depth + 9, 1.8), with: .color(t.brk))
    }

    // Dawn: the sun rises as time passes; the dotted rays are the time left.
    private func sunrise(_ c: inout GraphicsContext, _ size: CGSize) {
        let w = size.width, h = size.height, cx = w / 2, hz = h - 14
        let r = min(30, h * 0.3), e = 1 - f
        let sy = hz + r - CGFloat(e) * r * 2.1
        c.drawLayer { l in
            l.clip(to: Path(CGRect(x: 0, y: 0, width: w, height: hz)))
            if t.glow > 0 { l.addFilter(.shadow(color: accent.opacity(0.7), radius: 9)) }
            l.fill(circle(cx, sy, r), with: .radialGradient(Gradient(colors: [t.fg, accent, accent]), center: CGPoint(x: cx, y: sy), startRadius: 2, endRadius: r))
        }
        let n = 25, rr = min(w / 2 - 12, h - 20), lit = Int((Double(n) * f).rounded())
        for i in 0..<n {
            let a = Double.pi + Double.pi * Double(i) / Double(n - 1)
            c.fill(circle(cx + cos(a) * rr, hz + sin(a) * rr * 0.78, 2), with: .color(i < lit ? accent.opacity(0.9) : t.track))
        }
        c.stroke(Path { $0.move(to: CGPoint(x: 6, y: hz)); $0.addLine(to: CGPoint(x: w - 6, y: hz)) }, with: .color(t.muted), lineWidth: 1)
    }

    // A thin bar on a 25-mark scale.
    private func bar(_ c: inout GraphicsContext, _ size: CGSize) {
        let w = size.width, y = small ? size.height / 2 : size.height / 2 - 2, n = 25
        if !small {
            for i in 0...n {
                let x = 4 + (w - 8) * CGFloat(i) / CGFloat(n)
                c.stroke(Path { $0.move(to: CGPoint(x: x, y: y + 5)); $0.addLine(to: CGPoint(x: x, y: y + (i % 5 == 0 ? 13 : 9))) },
                         with: .color(t.track), lineWidth: 1)
            }
        }
        c.fill(Path(CGRect(x: 4, y: y - 1, width: w - 8, height: 2)), with: .color(t.track))
        glowing(&c, radius: 3) { $0.fill(Path(roundedRect: CGRect(x: 4, y: y - 2.5, width: (w - 8) * f, height: 5), cornerRadius: 2.5), with: .color(accent)) }
    }

    // One row of dim dots; the last one left glows.
    private func quietDots(_ c: inout GraphicsContext, _ size: CGSize) {
        let n = 25, g = min(11, (size.width - 16) / CGFloat(n)), x0 = (size.width - g * CGFloat(n - 1)) / 2
        let edge = Int((Double(n) * f).rounded())
        for i in 0..<n {
            let rim = i == edge - 1, lit = i < edge
            c.fill(circle(x0 + CGFloat(i) * g, size.height / 2, rim ? 2.8 : 2.2),
                   with: .color(rim ? accent : lit ? t.fg.opacity(0.45) : t.track))
        }
    }

    // A canopy of leaves: spent time falls away and fades.
    private func leaves(_ c: inout GraphicsContext, _ size: CGSize) {
        let g: CGFloat = small ? 9 : 12
        let cols = max(1, Int(size.width / g)), rows = max(1, Int(size.height / g))
        let x0 = (size.width - CGFloat(cols - 1) * g) / 2, edge = Int((Double(cols) * f).rounded())
        for i in 0..<cols {
            for j in 0..<rows {
                let lit = i < edge, k = (i * 7 + j * 13) % 5
                var l = c
                l.translateBy(x: x0 + CGFloat(i) * g, y: g / 2 + CGFloat(j) * g + (lit ? 0 : CGFloat(3 + k)))
                l.rotate(by: .radians(Double(k - 2) * 0.45 + (lit ? 0 : 1.2)))
                let leaf = Path(ellipseIn: CGRect(x: -4.2, y: -1.9, width: 8.4, height: 3.8))
                let color = lit ? (i >= edge - 2 ? accent.opacity(0.95) : t.fg.opacity(0.25 + 0.5 * Double(j) / Double(rows))) : t.track
                l.fill(leaf, with: .color(color))
            }
        }
    }

    // 25 bold blocks, one per minute.
    private func blocks(_ c: inout GraphicsContext, _ size: CGSize) {
        let n = 25, gap: CGFloat = 3, bw = (size.width - gap * CGFloat(n - 1)) / CGFloat(n)
        let edge = Int((Double(n) * f).rounded())
        for i in 0..<n {
            let r = CGRect(x: CGFloat(i) * (bw + gap), y: 2, width: bw, height: size.height - 4)
            if i < edge {
                c.fill(Path(r), with: .color(i == edge - 1 ? accent : t.fg))
            } else {
                c.stroke(Path(r.insetBy(dx: 0.75, dy: 0.75)), with: .color(t.fg), lineWidth: 1.5)
            }
        }
    }
}

/// The week in History: dots (three columns per day, one dot per 10 minutes) or bars, today in the accent.
struct WeekChart: View {
    var days: [DayStat]
    @Environment(\.theme) private var t

    var body: some View {
        let t = self.t
        Canvas { ctx, size in
            guard !days.isEmpty else { return }
            let gw = size.width / CGFloat(days.count)
            let maxMinutes = max(120, days.map(\.minutes).max() ?? 0)
            for (i, d) in days.enumerated() {
                let today = i == days.count - 1
                switch t.chart {
                case .bars:
                    let bw = min(18, gw * 0.45), bh = max(2, (size.height - 8) * CGFloat(d.minutes) / CGFloat(maxMinutes))
                    let r = CGRect(x: CGFloat(i) * gw + (gw - bw) / 2, y: size.height - 4 - bh, width: bw, height: bh)
                    ctx.fill(Path(roundedRect: r, cornerRadius: min(4, bw / 2)),
                             with: .color(today ? t.focus : t.fg.opacity(d.minutes > 0 ? 0.45 : 0.12)))
                case .dots:
                    let gap: CGFloat = 9, rad: CGFloat = 1.7
                    let rows = max(1, Int(size.height / gap))
                    let lit = min(rows, Int((Double(d.minutes) / 10).rounded(.up)))
                    let x0 = CGFloat(i) * gw + gw / 2 - gap
                    for k in 0..<3 {
                        for row in 0..<rows {
                            let on = (rows - 1 - row) < lit
                            let color = on ? (today ? t.focus.opacity(0.95) : t.fg.opacity(0.55 + 0.4 * Double(row) / Double(rows))) : t.track
                            ctx.fill(Path(ellipseIn: CGRect(x: x0 + CGFloat(k) * gap - rad, y: 6 + CGFloat(row) * gap - rad, width: rad * 2, height: rad * 2)),
                                     with: .color(color))
                        }
                    }
                }
            }
        }
        .accessibilityElement()
        .accessibilityLabel(days.map { "\($0.day.formatted(.dateTime.weekday(.wide))): \($0.minutes) minutes" }.joined(separator: ", "))
    }
}
