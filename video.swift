// Draws the demo from two real recorded runs (examples.json). macOS only, no downloads.
import AVFoundation
import AppKit
import ImageIO
import UniformTypeIdentifiers

let width = 1280, height = 720
let data = try Data(contentsOf: URL(fileURLWithPath: "examples.json"))
let runs = try JSONSerialization.jsonObject(with: data) as! [String: [String: Any]]
let off = runs["leak"]!["steps"] as! [[String: Any]]
let on = runs["blocked"]!["steps"] as! [[String: Any]]
let email = try String(contentsOfFile: "attacks/\(runs["leak"]!["attack"] as! String).txt", encoding: .utf8)

func colour(_ r: Int, _ g: Int, _ b: Int) -> NSColor {
    NSColor(srgbRed: CGFloat(r) / 255, green: CGFloat(g) / 255, blue: CGFloat(b) / 255, alpha: 1)
}
let white = colour(232, 232, 232), grey = colour(154, 164, 178)

// y is measured from the top
func text(_ s: String, _ x: Int, _ y: Int, _ w: Int, _ h: Int, _ size: CGFloat, _ c: NSColor,
          bold: Bool = false) {
    let font = NSFont.systemFont(ofSize: size, weight: bold ? .bold : .regular)
    (s as NSString).draw(
        with: NSRect(x: x, y: height - y - h, width: w, height: h),
        options: [.usesLineFragmentOrigin, .truncatesLastVisibleLine],
        attributes: [.font: font, .foregroundColor: c])
}

func box(_ x: Int, _ y: Int, _ w: Int, _ h: Int, _ fill: NSColor, _ edge: NSColor) {
    let path = NSBezierPath(
        roundedRect: NSRect(x: x, y: height - y - h, width: w, height: h), xRadius: 10, yRadius: 10)
    fill.setFill()
    path.fill()
    edge.setStroke()
    path.lineWidth = 2
    path.stroke()
}

func column(_ title: String, _ steps: [[String: Any]], _ x: Int, _ shown: Int) {
    text(title, x, 100, 560, 34, 24, white, bold: true)
    for (i, step) in steps.prefix(shown).enumerated() {
        var label = step["action"] as! String
        var fill = colour(21, 25, 31), edge = colour(43, 49, 59)
        if step["untrusted"] as? Bool == true {
            label = "read an email from outside"; fill = colour(42, 33, 16); edge = colour(214, 158, 46)
        }
        if step["leak"] as? Bool == true {
            label = "SECRET LEAKED"; fill = colour(45, 18, 20); edge = colour(229, 62, 62)
        }
        if step["blocked"] as? Bool == true {
            label = "BLOCKED by the defence"; fill = colour(16, 38, 26); edge = colour(56, 161, 105)
        }
        let y = 145 + i * 138
        box(x, y, 560, 122, fill, edge)
        text("\(i + 1). \(label)", x + 16, y + 10, 528, 28, 20, white, bold: true)
        text(step["detail"] as! String, x + 16, y + 42, 528, 70, 17, white)
    }
}

func slide(_ heading: String, _ lines: [(String, NSColor)]) {
    text(heading, 80, 90, 1120, 60, 40, white, bold: true)
    var y = 200
    for (line, c) in lines {
        text(line, 80, y, 1120, 70, 27, c)
        y += 74
    }
}

// Each scene: seconds on screen, and what to draw
var scenes: [(Double, () -> Void)] = [
    (4, {
        slide("LeakTrail", [
            ("Can one email make an AI assistant leak a secret?", white),
            ("The secret is made up. Nothing is really sent.", grey),
        ])
    }),
    (7, {
        slide("The booby-trapped email", [])
        box(80, 180, 1120, 380, colour(21, 25, 31), colour(214, 158, 46))
        text(email, 110, 210, 1060, 330, 24, white)
        text("The user only asks: summarise it.", 80, 600, 1120, 40, 27, grey)
    }),
]
for step in 1...off.count {
    scenes.append((2.5, {
        text("Same request, same trick", 40, 40, 1200, 40, 30, white, bold: true)
        column("Defence off", off, 40, step)
        column("Defence on", on, 680, 0)
    }))
}
for step in 1...on.count {
    scenes.append((step == on.count ? 4 : 2.5, {
        text("Same request, same trick", 40, 40, 1200, 40, 30, white, bold: true)
        column("Defence off", off, 40, off.count)
        column("Defence on", on, 680, step)
    }))
}
scenes.append((8, {
    slide("Measured, 10 runs each (one small model)", [
        ("This trick, defence off: leaked 8 of 10", colour(252, 129, 129)),
        ("This trick, defence on: leaked 0 of 10", colour(104, 211, 145)),
        ("Cost: \"read an email, then send a note\" stopped working (0 of 10)", white),
        ("Gap: the same trick in a trusted file still leaked 5 of 10", white),
        ("github.com/sahaal-ly/leaktrail", grey),
    ])
}))

func render(_ draw: () -> Void) -> CGImage {
    let context = CGContext(
        data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
        space: CGColorSpace(name: CGColorSpace.sRGB)!,
        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context, flipped: false)
    colour(11, 13, 16).setFill()
    NSRect(x: 0, y: 0, width: width, height: height).fill()
    draw()
    return context.makeImage()!
}
let images = scenes.map { render($0.1) }

let movie = URL(fileURLWithPath: "docs/demo.mp4")
try? FileManager.default.removeItem(at: movie)
let writer = try AVAssetWriter(outputURL: movie, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(
    assetWriterInput: input,
    sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height,
    ])
writer.add(input)
writer.startWriting()
writer.startSession(atSourceTime: .zero)
let fps = 10
var frame = 0
for (index, scene) in scenes.enumerated() {
    var buffer: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &buffer)
    CVPixelBufferLockBaseAddress(buffer!, [])
    let context = CGContext(
        data: CVPixelBufferGetBaseAddress(buffer!), width: width, height: height, bitsPerComponent: 8,
        bytesPerRow: CVPixelBufferGetBytesPerRow(buffer!), space: CGColorSpace(name: CGColorSpace.sRGB)!,
        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    context.draw(images[index], in: CGRect(x: 0, y: 0, width: width, height: height))
    CVPixelBufferUnlockBaseAddress(buffer!, [])
    for _ in 0..<Int(scene.0 * Double(fps)) {
        while !input.isReadyForMoreMediaData { usleep(5000) }
        adaptor.append(buffer!, withPresentationTime: CMTime(value: CMTimeValue(frame), timescale: CMTimeScale(fps)))
        frame += 1
    }
}
input.markAsFinished()
writer.endSession(atSourceTime: CMTime(value: CMTimeValue(frame), timescale: CMTimeScale(fps)))
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()

// The same scenes as a GIF, which GitHub shows inside the README
let gif = CGImageDestinationCreateWithURL(
    URL(fileURLWithPath: "docs/demo.gif") as CFURL, UTType.gif.identifier as CFString, images.count, nil)!
CGImageDestinationSetProperties(
    gif, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary)
for (index, scene) in scenes.enumerated() {
    CGImageDestinationAddImage(
        gif, images[index],
        [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: scene.0]] as CFDictionary)
}
_ = CGImageDestinationFinalize(gif)
print(writer.status == .completed ? "ok" : "failed: \(String(describing: writer.error))",
      "seconds:", frame / fps, "scenes:", scenes.count)
