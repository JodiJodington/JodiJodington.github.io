from pathlib import Path
import textwrap
from PIL import Image, ImageDraw, ImageFont
import shutil
import subprocess
from bs4 import BeautifulSoup

def main():
    if Path("out/").exists():
        shutil.rmtree("out/")
    Path("out/").mkdir()
    Path("out/blogs").mkdir()
    Path("out/images").mkdir()
    Path("out/images/blogs").mkdir()
    Path("cache/").mkdir(exist_ok=True)
    Path("cache/blogs").mkdir(exist_ok=True)
    tail = open("tail.html", "r").read()
    with open("out/index.html", "w") as new:
        with open("index.html", "r") as old:
            new.write(prepareHeaderForFile("index.html", "Home"))
            new.write(old.read())
            new.write(tail)
    with open("out/contact.html", "w") as new:
        with open("contact.html", "r") as old:
            new.write(prepareHeaderForFile("contact.html", "Contact Me"))
            new.write(old.read())
            new.write(tail)
    with open("out/styles.css", "w") as new:
        with open("styles.css", "r") as old:
            new.write(old.read())
    with open("out/blogs.html", "w") as blogs_html:
        blogs_html.write(prepareHeaderForFile("blogs.html", "Blogs List"))
        blogs_html.write("<ul>")
        for blog in BLOGS:
            old_path = blog[0]
            if blog[0].endswith(".typ"):
                old_path = typstToHtml(blog[0])
            with open(f"out/blogs/{Path(old_path).name}", "w") as new:
                with open(old_path, "r") as old:
                    new.write(prepareHeaderForFile(old_path, blog[1]))
                    new.write(old.read())
                    new.write(tail)
                    blogs_html.write(f"<li> <a href='blogs/{Path(old_path).name}'>{blog[1]}</a> </li>")
        blogs_html.write("</ul>")
        blogs_html.write(tail)

def prepareHeaderForFile(file, title):
    header = open("header.html", "r").read()
    header = header.replace("INSERT_TITLE_HERE", title)
    header = header.replace("INSERT_OG_URL_HERE", f"{BASE_URL}/file")
    header = header.replace("INSERT_OG_IMAGE_URL_HERE", getImageUrlForFile(file, title))
    return header

def getImageUrlForFile(file, text):
    path = f"images/{file}.png"
    cache_path = f"cache/{file}.png"
    out_path = f"out/{path}"

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(cache_path).parent.mkdir(parents=True, exist_ok=True)

    if Path(cache_path).exists():
        shutil.copy(cache_path, f"out/{path}")
    else:
        img = generateImageWithText(text)
        img.save(cache_path)
        img.save(out_path)
    return f"{BASE_URL}/{path}"

def generateImageWithText(text):
    img = Image.new('RGB', (1200, 630), color=(100, 100, 100))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(100)
    wrapped_text = textwrap.fill(text, width=25, break_long_words=False, subsequent_indent='    ')
    draw.multiline_text((img.width // 2, img.height // 2), wrapped_text, font=font, fill=(255, 255, 255), anchor="mm")
    return img

def typstToHtml(typst_file):
    out = f"cache/{typst_file.replace(".typ", ".html")}"
    if subprocess.run(["typst", "compile", "--features", "html", "--format", "html", typst_file, out]).returncode != 0:
        print("failed to run typst")

    old_contents = None
    with open(out, "r") as f:
        old_contents = f.read()
    soup = BeautifulSoup(old_contents, "html.parser")
    # get rid of <!DOCTYPE html>
    soup.contents[0].decompose()
    soup.html.unwrap()
    soup.head.decompose()
    soup.body.unwrap()
    with open(out, "w") as f:
        f.write(str(soup))
    return out

BLOGS = [('blogs/nietzsche_antichrist_57.html', "An Interesting Aphorism from Nietzsche's The Antichrist"),
         ('blogs/hbomb.typ', 'Thoughts on The New Hbomberguy Adobe Video')]
BASE_URL = "https://JodiJodington.github.io"

if __name__ == "__main__":
    main()
