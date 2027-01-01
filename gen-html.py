from html import make_html_w_doctype, div, img, a, pre, span, p, link, meta
from syntax_highlighter import tokenize
from syntax_highlighter_js import tokenize as tokenize_js
from get_posts import get_posts
from PIL import Image
import os

tokenize_f = {"python": tokenize, "js": tokenize_js}

class keygetter(dict):
  def __getitem__(self, key):
    dirname = os.path.dirname(__file__)
    filepath = os.path.join(dirname, key)
    return open(filepath, "r").read()

def get_code_block(lang, text, scale):
  tokens = tokenize_f[lang](text)
  html_output = []
  for token in tokens:
    html_output.append(span({"class": token["type"]}, text[token["starts"]: token["ends"]]))
  return pre(*html_output)

def get_text_paragraphs(text, scale):
  ps = []
  text = (text % keygetter())
  paragraphs = text.split("\n")
  seek_code = False

  code = ""
  lang = ""
  for paragraph in paragraphs:
    if paragraph.startswith("image:"):
      path = paragraph[len("image:"):]
      if ":" in path:
        path, width = path.split(":")
        width = int(width)
        pngf = Image.open(os.path.join(os.path.dirname(__file__), path.lstrip("/")))
        pngwidth, pngheight = pngf.size
        rat = width / pngwidth
        height = int(pngheight * rat)
      else:
        width = 512
        height = 512
      ps.append(div({"class": "image-block"}, img({
        "width": width,
        "height": height,
        "alt": path,
        "src": path
      })))
    elif paragraph.startswith("- code"):
      if ":" in paragraph:
        lang = paragraph[paragraph.index(':')+1:paragraph.index(' -')]
      if seek_code:
        ps.append(get_code_block(lang, code, scale))
        seek_code = False
        code = ""
      else:
        seek_code = True
    else:
      if seek_code:
        code += paragraph + "\n"
      else:
        ps.append(p(paragraph))
  return ps

#<link rel="preconnect" href="https://fonts.googleapis.com">
#<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

def write_html(filename, title, *content):
  html = make_html_w_doctype(
    {"title": title, "favicon_url": "/favicon.png",
    "styles": ["/style-plain.css", "https://fonts.googleapis.com/css2?family=Roboto+Mono:ital,wght@0,100..700;1,100..700&family=Roboto:ital,wght@0,100..900;1,100..900&display=swap"],
    "head_tags": [
      meta({"name": "description", "content": "Personal web page of Fatih Erikli"}),
      link({"rel": "preconnect", "href": "https://fonts.googleapis.com"}),
      link({"rel": "preconnect", "href": "https://fonts.gstatic.com", "crossorigin": True}),
    ],
    "scripts": []},
    div({"class": "container"}, *content,
      div({"class": "footer"},
        a({"href": "https://instagram.com/fatiherikli9278"}, "instagram"), " ",
        a({"href": "https://linkedin.com/in/fatih-erikli-2a8315337"}, "linkedin"), " ",
        a({"href": "https://github.com/fatih-erikli-potato"}, "github"), " ",
        a({"href": "https://x.com/erikli7703"}, "x"),
      )
    ),
  )
  with open(filename, "w") as f:
    f.write(html)

posts = []
posts = get_posts()
posts_tags = []
for post in posts:
  print(post["date"])
  posts_tags.append(
    div({"class": "text-block blog-post-title"},
      div({"class": "date"}, post["date"]),
      a({"href": "blog/{0}.html".format(post["slug"])}, post["title"])
    )
  )
write_html("index.html", "Fatih Erikli's Personal Web Page", div(
  img({"src": "me.jpg", "class": "me", "alt": "Fatih Erikli", "width": "120px", "height": "120px", "style": {"border-radius": "10px"}}),
  div({"class": "header"}, "ABOUT ME"),
  div({"class": "text-block"}, "I am Fatih Erikli. I am a freelance full-stack software developer."),
  div({"class": "header"}, "BLOG"),
  *posts_tags,
  div({"class": "header"}, "DEMOS"),
  div({"class": "demo"},
    a({"class": "demo-title", "href": "https://iceland-seven.vercel.app", "target": "_blank"}, "https://iceland-seven.vercel.app"),
    div("Voxel blocks sharing app with authentication. Built with nextjs. Deployed on vercel.")
  ),
  div({"class": "demo"},
    a({"class": "demo-title", "href": "https://sheets-rosy.vercel.app", "target": "_blank"}, "https://sheets-rosy.vercel.app"),
    div("Simple sheets sharing app. I am creating an excel interpreter, it is not included in demo yet.")
  ),
  div({"class": "demo"},
    a({"class": "demo-title", "href": "https://fatih-erikli-potato.github.io/bezier-surfaces/", "target": "_blank"}, "https://fatih-erikli-potato.github.io/bezier-surfaces/"),
    div("Bezier surface editing app with grouping, split, slice features.")
  ),
  div({"class": "demo"},
    a({"class": "demo-title", "href": "https://fatih-erikli-potato.github.io/path-draw/", "target": "_blank"}, "https://fatih-erikli-potato.github.io/path-draw/"),
    div("Bezier path drawing tool with infinite zoom.")
  ),
  div({"class": "demo"},
    a({"class": "demo-title", "href": "https://fatih-erikli.github.io/solitaire/", "target": "_blank"}, "https://fatih-erikli.github.io/solitaire/"),
    div("Solitaire game implemented in Javascript.")
  )
))

for post in posts:
  write_html("blog/{0}.html".format(post["slug"]), post["title"],
    div({"class": "text-block"}, a({"href": "/"}, "home")),
    div({"class": "header"}, post["title"]),
    div({"class": "date"}, post["date"]),
    *get_text_paragraphs(post["content"], 0.05)
  )