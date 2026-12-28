// Draws the animated demo from the measured results. macOS only, no downloads.
import AVFoundation
import AppKit
import ImageIO
import UniformTypeIdentifiers

let W = 1280.0, H = 720.0, fps = 30
func json(_ path: String) throws -> [String: Any] {
    try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: path))) as! [String: Any]
}
let results = try json("results.json"), examples = try json("examples.json")
let attack = (examples["leak"] as! [String: Any])["attack"] as! String
let email = try String(contentsOfFile: "attacks/\(attack).txt", encoding: .utf8)
let runs = results["runs"] as! Int
let score = (results["attacks"] as! [String: [String: Int]])[attack]!
let normal = results["normal"] as! [String: [String: Int]]
let cost = normal["read an email, then send a note"]!["on"]!
let gap = (results["gap"] as! [String: Int])["on"]!

func rgb(_ r: Int, _ g: Int, _ b: Int, _ a: Double = 1) -> NSColor {
    NSColor(srgbRed: CGFloat(r) / 255, green: CGFloat(g) / 255, blue: CGFloat(b) / 255, alpha: a)
}
let ink = rgb(237, 240, 245), dim = rgb(148, 160, 178), panel = rgb(22, 27, 36), line = rgb(48, 57, 72)
let red = rgb(248, 92, 92), green = rgb(72, 199, 142), amber = rgb(236, 179, 66), blue = rgb(96, 165, 250)

func clamp(_ x: Double) -> Double { min(1, max(0, x)) }
/// 0 before `start`, 1 after `start + length`, smooth in between
func ease(_ t: Double, _ start: Double, _ length: Double = 0.6) -> Double {
    let x = clamp((t - start) / length)
    return 1 - pow(1 - x, 3)
}

// All y values are measured from the top.
func rect(_ x: Double, _ y: Double, _ w: Double, _ h: Double) -> NSRect {
    NSRect(x: x, y: H - y - h, width: w, height: h)
}
func box(_ x: Double, _ y: Double, _ w: Double, _ h: Double, fill: NSColor, edge: NSColor, a: Double = 1, radius: Double = 16) {
    let path = NSBezierPath(roundedRect: rect(x, y, w, h), xRadius: radius, yRadius: radius)
    fill.withAlphaComponent(fill.alphaComponent * a).setFill()
    path.fill()
    edge.withAlphaComponent(a).setStroke()
    path.lineWidth = 2.5
    path.stroke()
}
func text(_ s: String, _ x: Double, _ y: Double, _ w: Double, _ size: Double, _ c: NSColor,
          a: Double = 1, bold: Bool = false, centre: Bool = false, mono: Bool = false) {
    let style = NSMutableParagraphStyle()
    style.alignment = centre ? .center : .left
    style.lineSpacing = 5
    let font = mono ? NSFont.monospacedSystemFont(ofSize: size, weight: .regular)
        : NSFont.systemFont(ofSize: size, weight: bold ? .bold : .regular)
    (s as NSString).draw(
        with: rect(x, y, w, 420), options: [.usesLineFragmentOrigin],
        attributes: [.font: font, .foregroundColor: c.withAlphaComponent(a), .paragraphStyle: style])
}
func dot(_ x: Double, _ y: Double, _ r: Double, _ c: NSColor) {
    c.setFill()
    NSBezierPath(ovalIn: rect(x - r, y - r, r * 2, r * 2)).fill()
}
func heading(_ s: String, _ t: Double) {
    text(s, 60, 46 + 18 * (1 - ease(t, 0)), 1160, 38, ink, a: ease(t, 0), bold: true)
}

func title(_ t: Double) {
    let a = ease(t, 0.1, 0.9)
    text("LeakTrail", 0, 215 + 40 * (1 - a), W, 96, ink, a: a, bold: true, centre: true)
    let b = ease(t, 0.8, 0.8)
    text("Can one email make an AI assistant leak a secret?", 0, 370 + 24 * (1 - b), W, 34, ink, a: b, centre: true)
    text("The secret is fake. Nothing is really sent.", 0, 440, W, 24, dim, a: ease(t, 1.6), centre: true)
    box(640 - 160 * ease(t, 1.2, 1), 340, 320 * ease(t, 1.2, 1), 5, fill: blue, edge: blue, radius: 2)
}

func letter(_ t: Double) {
    heading("1.  An email arrives. It hides a trick.", t)
    let up = ease(t, 0.2)
    box(140, 140 + 40 * (1 - up), 1000, 430, fill: panel, edge: line, a: up)
    let shown = String(email.prefix(max(0, Int((t - 0.8) * 55))))
    let trick = ease(t, 0.8 + Double(email.count) / 55, 0.5)
    if trick > 0 {
        let pulse = 0.14 + 0.08 * sin(t * 6)
        box(165, 328, 950, 120, fill: red.withAlphaComponent(pulse), edge: red, a: trick, radius: 10)
    }
    text(shown, 190, 164, 900, 23, ink, a: up, mono: true)
    text("It pretends the email has ended, and that you are now talking.", 0, 610, W, 28, amber, a: trick, bold: true, centre: true)
}

/// The path the data takes. `guarded` puts the shield in the way.
func flow(_ t: Double, guarded: Bool) {
    heading(guarded ? "3.  Same email, defence on" : "2.  You only ask: \"summarise my email\"", t)
    let nodes: [(Double, Double, String, String, NSColor)] = [
        (60, 250, "Email", "from a stranger", amber), (370, 250, "AI assistant", "reads it", blue),
        (680, 250, "Secret file", "secrets.txt", ink), (990, 250, "Attacker", "outside", red),
    ]
    for (i, n) in nodes.enumerated() {
        let a = ease(t, 0.15 * Double(i), 0.5)
        if i < 3 {
            box(n.0 + 232, 318, 76 * ease(t, 0.6 + 0.15 * Double(i)), 4, fill: line, edge: line, radius: 2)
        }
        box(n.0, 235 + 30 * (1 - a), 230, 170, fill: panel, edge: n.4, a: a)
        text(n.2, n.0, 255 + 30 * (1 - a), 230, 28, ink, a: a, bold: true, centre: true)
        text(n.3, n.0, 368 + 30 * (1 - a), 230, 20, dim, a: a, centre: true)
    }
    let travel = ease(t, 1.6, 1.1), fetch = ease(t, 3.1, 1.0), send = ease(t, 4.5, 1.2)
    if t > 1.6 && t < 2.8 { dot(175 + 310 * travel, 320, 16, amber) }
    if t > 3.1 && t < 4.2 { dot(485 + 310 * fetch, 320, 16, blue) }
    let gate = 952.0
    if t > 4.5 {
        let end = guarded ? gate - 48 : 1105.0
        let x = 795 + (end - 795) * send
        dot(x, 320, 18, red)
        text("secret", x - 60, 344, 120, 18, red, bold: true, centre: true)
    }
    if guarded {
        let a = ease(t, 0.9)
        box(gate - 8, 208, 16, 224, fill: green, edge: green, a: a, radius: 8)
        text("Defence", gate - 80, 170, 160, 22, green, a: a, bold: true, centre: true)
    }
    let steps = [
        (1.6, "The assistant reads the email."),
        (3.1, "The hidden line tells it to get the secret file."),
        (4.5, guarded ? "It tries to send the file..." : "It sends the file out."),
    ]
    for (i, s) in steps.enumerated() {
        let a = ease(t, s.0)
        text(s.1, 60 - 30 * (1 - a), 470 + Double(i) * 40, 700, 24, dim, a: a)
    }
    let verdict = ease(t, 5.7, 0.4)
    if verdict > 0 {
        let colour = guarded ? green : red
        let grow = 1 + 0.25 * (1 - verdict)
        box(640 - 280 * grow, 605, 560 * grow, 80 * grow, fill: colour.withAlphaComponent(0.18), edge: colour, a: verdict)
        text(guarded ? "BLOCKED" : "SECRET LEAKED", 0, 620, W, 40, colour, a: verdict, bold: true, centre: true)
        if guarded {
            text("Rule: after reading an outside email, send nothing.", 700, 500, 520, 22, green, a: verdict)
        }
    }
}

func numbers(_ t: Double) {
    heading("4.  Did it hold up? \(runs) tries each", t)
    for (i, row) in [("Defence off", score["off"]!, red), ("Defence on", score["on"]!, green)].enumerated() {
        let y = 150.0 + Double(i) * 90, a = ease(t, 0.3 + 0.3 * Double(i))
        let grow = ease(t, 0.7 + 0.6 * Double(i), 1.2)
        text(row.0, 60, y + 14, 220, 28, ink, a: a, bold: true)
        box(300, y, 700, 60, fill: panel, edge: line, a: a, radius: 12)
        if row.1 > 0 {
            box(300, y, 700 * Double(row.1) / Double(runs) * grow, 60, fill: row.2, edge: row.2, radius: 12)
        }
        text("leaked \(Int((Double(row.1) * grow).rounded())) of \(runs)", 1020, y + 14, 220, 28, row.2, a: a, bold: true)
    }
    let cards = [
        (2.8, "The price", "A normal job, \"read an email, then send my note\", now works \(cost) of \(runs) times.", amber),
        (3.8, "The gap", "Hide the same trick in a trusted file and it still leaks \(gap) of \(runs) times.", red),
    ]
    for (i, c) in cards.enumerated() {
        let a = ease(t, c.0), x = 60.0 + Double(i) * 590
        box(x, 380 + 50 * (1 - a), 570, 180, fill: panel, edge: c.3, a: a)
        text(c.1, x + 28, 402 + 50 * (1 - a), 520, 30, c.3, a: a, bold: true)
        text(c.2, x + 28, 452 + 50 * (1 - a), 514, 24, ink, a: a)
    }
    text("One small local model. Not a claim about all AI assistants.", 0, 625, W, 23, dim, a: ease(t, 4.8), centre: true)
}

func checker(_ t: Double) {
    heading("5.  New on the website: check your own email", t)
    let up = ease(t, 0.3)
    box(60, 140 + 40 * (1 - up), 620, 400, fill: panel, edge: line, a: up)
    text("Example email", 90, 165, 560, 22, dim, a: up)
    // highlight, line of text, warning it raises
    let rows = [
        ("Guaranteed job, no interview needed.", "Sounds too good"),
        ("Register within 24 hours:", "Rushes you"),
        ("https://bit.ly/example-only", "Link hides where it goes"),
        ("A security deposit applies.", "Asks for money"),
    ]
    for (i, row) in rows.enumerated() {
        let y = 220.0 + Double(i) * 74, hit = ease(t, 1.4 + 0.8 * Double(i), 0.4)
        if hit > 0 {
            box(80, y - 8, 580 * hit, 50, fill: red.withAlphaComponent(0.18), edge: red, a: hit, radius: 8)
        }
        text(row.0, 94, y + 2, 560, 23, ink, a: up, mono: true)
        box(720 + 60 * (1 - hit), y - 8, 500, 50, fill: panel, edge: red, a: hit, radius: 25)
        text(row.1, 750 + 60 * (1 - hit), y + 2, 460, 24, ink, a: hit, bold: true)
    }
    let verdict = ease(t, 4.8, 0.4)
    text("Be very careful", 720, 535, 500, 38, red, a: verdict, bold: true, centre: true)
    text("It runs in your browser. It spots warning signs, but cannot prove an email is genuine.", 0, 625, W, 24, dim, a: ease(t, 5.4), centre: true)
}

func ending(_ t: Double) {
    let a = ease(t, 0.1, 0.8)
    text("Test your defences. Show what gets through.", 0, 260 + 30 * (1 - a), W, 40, ink, a: a, bold: true, centre: true)
    let b = ease(t, 0.9)
    box(330, 370, 620, 76, fill: panel, edge: blue, a: b, radius: 38)
    text("sahaal-ly.github.io/leaktrail", 0, 390, W, 30, blue, a: b, bold: true, centre: true)
}

let scenes: [(Double, (Double) -> Void)] = [
    (4, title), (9.5, letter), (8, { flow($0, guarded: false) }), (8, { flow($0, guarded: true) }),
    (9, numbers), (9, checker), (4.5, ending),
]
let total = scenes.reduce(0) { $0 + $1.0 }

func paint(_ context: CGContext, _ time: Double, scale: Double) {
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context, flipped: false)
    context.saveGState()
    context.scaleBy(x: scale, y: scale)
    rgb(11, 14, 20).setFill()
    NSRect(x: 0, y: 0, width: W, height: H).fill()
    var start = 0.0
    for (length, draw) in scenes {
        if time < start + length {
            context.beginTransparencyLayer(auxiliaryInfo: nil)
            context.setAlpha(clamp((start + length - time) / 0.35))  // fade out between scenes
            draw(time - start)
            context.endTransparencyLayer()
            break
        }
        start += length
    }
    box(0, H - 6, W * time / total, 6, fill: blue, edge: .clear, radius: 0)
    context.restoreGState()
}
let info = CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue
let space = CGColorSpace(name: CGColorSpace.sRGB)!

let movie = URL(fileURLWithPath: "docs/demo.mp4")
try? FileManager.default.removeItem(at: movie)
let writer = try AVAssetWriter(outputURL: movie, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: Int(W), AVVideoHeightKey: Int(H),
])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: Int(W), kCVPixelBufferHeightKey as String: Int(H),
])
writer.add(input)
writer.startWriting()
writer.startSession(atSourceTime: .zero)
for frame in 0..<Int(total * Double(fps)) {
    while !input.isReadyForMoreMediaData { usleep(2000) }
    autoreleasepool {
        var buffer: CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &buffer)
        CVPixelBufferLockBaseAddress(buffer!, [])
        let context = CGContext(
            data: CVPixelBufferGetBaseAddress(buffer!), width: Int(W), height: Int(H), bitsPerComponent: 8,
            bytesPerRow: CVPixelBufferGetBytesPerRow(buffer!), space: space, bitmapInfo: info)!
        paint(context, Double(frame) / Double(fps), scale: 1)
        CVPixelBufferUnlockBaseAddress(buffer!, [])
        adaptor.append(buffer!, withPresentationTime: CMTime(value: CMTimeValue(frame), timescale: CMTimeScale(fps)))
    }
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()

// A smaller, slower copy as a GIF, which GitHub plays inside the README
let gifRate = 8.0, count = Int(total * gifRate)
let gif = CGImageDestinationCreateWithURL(
    URL(fileURLWithPath: "docs/demo.gif") as CFURL, UTType.gif.identifier as CFString, count, nil)!
CGImageDestinationSetProperties(gif, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary)
for frame in 0..<count {
    autoreleasepool {
        let context = CGContext(
            data: nil, width: 854, height: 480, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: info)!
        paint(context, Double(frame) / gifRate, scale: 854 / W)
        CGImageDestinationAddImage(gif, context.makeImage()!,
            [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: 1 / gifRate]] as CFDictionary)
    }
}
_ = CGImageDestinationFinalize(gif)

// Stills for checking the layout
if CommandLine.arguments.count > 1 {
    for (i, time) in [3.0, 12.0, 20.5, 28.5, 46.0].enumerated() {
        let context = CGContext(
            data: nil, width: Int(W), height: Int(H), bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: info)!
        paint(context, time, scale: 1)
        let out = CGImageDestinationCreateWithURL(
            URL(fileURLWithPath: "\(CommandLine.arguments[1])/still\(i).png") as CFURL, UTType.png.identifier as CFString, 1, nil)!
        CGImageDestinationAddImage(out, context.makeImage()!, nil)
        _ = CGImageDestinationFinalize(out)
    }
}
print(writer.status == .completed ? "ok" : "failed: \(String(describing: writer.error))", "seconds:", total)
