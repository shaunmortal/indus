import Foundation
import Vision
import AppKit
// usage: ocr <image> ; prints "x y w h<TAB>text" in pixel coords, origin top-left
let path = CommandLine.arguments[1]
guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let W = Double(cg.width), H = Double(cg.height)
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
req.usesLanguageCorrection = false
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
for obs in (req.results ?? []) {
    guard let c = obs.topCandidates(1).first else { continue }
    let b = obs.boundingBox
    print(String(format: "%.0f %.0f %.0f %.0f\t%@", b.minX * W, (1 - b.maxY) * H, b.width * W, b.height * H, c.string))
}
