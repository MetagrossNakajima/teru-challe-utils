import argparse
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "k-font/keifont.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size: int) -> ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_card(
    source: Image.Image, number: int, out_path: Path, letter_spacing: int = 0
) -> None:
    img = source.copy()
    w, h = img.size
    font_size = int(w * 0.25)
    font = load_font(font_size)
    stroke_width = max(3, font_size // 16)

    draw = ImageDraw.Draw(img)
    text = f"{number}"

    if len(text) <= 1 or letter_spacing == 0:
        draw.text(
            (w / 2, h / 2),
            text,
            anchor="mm",
            font=font,
            fill="white",
            stroke_width=stroke_width,
            stroke_fill="#cc0808",
        )
    else:
        widths = [font.getlength(ch) for ch in text]
        total = sum(widths) + letter_spacing * (len(text) - 1)
        cursor = w / 2 - total / 2
        for ch, cw in zip(text, widths):
            draw.text(
                (cursor + cw / 2, h / 2),
                ch,
                anchor="mm",
                font=font,
                fill="white",
                stroke_width=stroke_width,
                stroke_fill="#cc0808",
            )
            cursor += cw + letter_spacing

    img.save(out_path)


def resolve_numbers(args: argparse.Namespace) -> list[int]:
    if args.number is not None:
        return [args.number]
    return list(range(args.start, args.end + 1))


def main() -> None:
    parser = argparse.ArgumentParser(description="卓番号カード (X-N) 生成スクリプト")
    parser.add_argument("--start", type=int, default=1, help="開始番号 (default: 1)")
    parser.add_argument("--end", type=int, default=100, help="終了番号 (default: 100)")
    parser.add_argument("--number", type=int, help="単発指定 (指定時は start/end を無視)")
    parser.add_argument("--source", type=Path, default=Path("卓番号カード.png"))
    parser.add_argument("--output-root", type=Path, default=Path("output"))
    parser.add_argument(
        "--letter-spacing",
        type=int,
        default=0,
        help="文字間のピクセル数 (2桁以上で有効, default: 0)",
    )
    args = parser.parse_args()

    numbers = resolve_numbers(args)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = args.output_root / timestamp
    out_dir.mkdir(parents=True, exist_ok=True)

    source = Image.open(args.source).convert("RGBA")
    print(f"source: {args.source} ({source.size[0]}x{source.size[1]})")
    print(f"output: {out_dir}/")

    for n in numbers:
        out_path = out_dir / f"{n}番卓.png"
        render_card(source, n, out_path, letter_spacing=args.letter_spacing)
        print(f"  wrote {out_path.name}")

    print(f"done: {len(numbers)} file(s)")


if __name__ == "__main__":
    main()
