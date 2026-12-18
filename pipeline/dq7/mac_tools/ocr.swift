import Foundation
import Vision
import AppKit
// usage: swift ocr.swift img1.jpg [img2.jpg ...]  -> TSV: file x y w h text  (pixel coords, origin top-left)
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let W = CGFloat(cg.width), H = CGFloat(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["ja-JP", "en-US"]
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let name = (path as NSString).lastPathComponent
    for o in req.results ?? [] {
        guard let t = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        let x = Int(b.minX * W), y = Int((1 - b.maxY) * H), w = Int(b.width * W), h = Int(b.height * H)
        print("\(name)\t\(x)\t\(y)\t\(w)\t\(h)\t\(t.string)")
    }
}
