# MarkItDown setup, plugins, Azure and security notes

Notes from installing Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) from source, wiring in everything its repo lists (plugins, APIs, Azure Document Intelligence, Azure Content Understanding), running every test suite, and reading the code for security problems.

Tested on 2026-12-17 in a Linux sandbox with Python 3.13.18.

| Package | Version installed | Where it came from |
|---|---|---|
| markitdown | 0.1.10 (upstream commit 3ad018d) | `packages/markitdown` |
| markitdown-ocr | 0.1.3 | `packages/markitdown-ocr` |
| markitdown-sample-plugin | 0.1.0a1 | `packages/markitdown-sample-plugin` |
| markitdown-mcp | 0.0.1a9 | `packages/markitdown-mcp` |

The scripts I ran are in [`scripts/`](scripts/).

---

## 1. Install

```bash
git clone git@github.com:microsoft/markitdown.git
cd markitdown
pip install -e 'packages/markitdown[all]'
```

Two small things about the command as originally written:

- It ended with `'packages/markitdown[all]' .`. That trailing `.` points pip at the repo root, which has no `pyproject.toml`, so pip stops with "Directory '.' is not installable". The upstream README only uses the `packages/markitdown[all]` part, so drop the dot.
- The README clones over SSH. That worked here, but if you don't have an SSH key set up on a machine, use `https://github.com/microsoft/markitdown.git` instead.

Use a virtual environment if you can (`python -m venv .venv && source .venv/bin/activate`). pip warns loudly when you install as root and it's right to.

Then the rest of the repo's packages, plus the tools I used for testing:

```bash
pip install -e packages/markitdown-ocr -e packages/markitdown-sample-plugin -e packages/markitdown-mcp
pip install openai
```

`[all]` pulls in the PDF, Word, PowerPoint, Excel, Outlook, audio, YouTube, Azure Document Intelligence and Azure Content Understanding dependencies. You can install them one at a time too, for example `pip install 'markitdown[pdf,docx,pptx]'`.

## 2. Run it

```bash
markitdown path-to-file.pdf -o document.md      # write to a file
cat path-to-file.pdf | markitdown               # pipe it in, Markdown comes out on stdout
markitdown path-to-file.pdf > document.md       # same as -o, using shell redirection
markitdown < path-to-file.pdf                   # stdin without cat
```

Both forms worked on a test PDF. When you pipe, MarkItDown has no filename to go on, so it guesses the type from the bytes. If it guesses wrong, give it a hint with `-x .pdf` or `-m application/pdf`.

One thing I noticed: a PDF table with no ruling lines came out as a flat list of cells, not a Markdown table. That's the offline PDF converter. Azure Document Intelligence (section 6) is the better option when tables matter.

## 3. What's in the repo

| Package | What it is |
|---|---|
| `markitdown` | The core library and the `markitdown` command |
| `markitdown-ocr` | A plugin that reads text out of images inside PDF, DOCX, PPTX and XLSX files, using an LLM with vision |
| `markitdown-sample-plugin` | A tiny example plugin (an RTF converter skeleton) to copy when you write your own |
| `markitdown-mcp` | An MCP server that exposes one tool, `convert_to_markdown(uri)` |

Formats the core handles: PDF, Word, PowerPoint, Excel (old and new), Outlook messages, EPUB, images (metadata and optional captions), audio (metadata and optional transcription), HTML, CSV, JSON, XML, Jupyter notebooks, RSS and Atom feeds, ZIP files (it walks the contents), YouTube URLs, Wikipedia pages and Bing result pages.

## 4. Plugins

Plugins are off by default. Turn them on with `--use-plugins` or `enable_plugins=True`.

```bash
markitdown --list-plugins
markitdown --use-plugins path-to-file.pdf
```

On this install the list shows two:

```
  * sample_plugin   (package: markitdown_sample_plugin)
  * ocr             (package: markitdown_ocr)
```

MarkItDown finds plugins through the Python entry point group `markitdown.plugin`. Anything you install that registers there shows up in that list.

**markitdown-ocr** registers four converters (PDF, DOCX, PPTX, XLSX) at priority -1.0, so they run before the built-in ones at 0.0. Each embedded image goes to an OpenAI-compatible vision model and the text it returns is slotted in next to the surrounding content. Scanned PDFs with no text layer get rendered page by page and sent whole. Use it from Python:

```python
from markitdown import MarkItDown
from openai import OpenAI          # or AzureOpenAI

md = MarkItDown(
    enable_plugins=True,
    llm_client=OpenAI(),
    llm_model="gpt-4o",
    # llm_prompt="Extract all text, keep table structure.",   # optional
)
print(md.convert("scan.pdf").markdown)
```

Two things that differ from what the OCR README says:

1. **The CLI example doesn't work.** The README shows `markitdown document.pdf --use-plugins --llm-client openai --llm-model gpt-4o`. This build has no `--llm-client` or `--llm-model` flag and exits with "unrecognized arguments". Use the Python API above.
2. **With no LLM client, the plugin still changes PDF output.** The README says OCR is skipped and the built-in converter is used. In practice the plugin's own PDF converter still handles the file: output gained `## Page 1` headings and the table cells joined onto one line instead of one cell per paragraph. Same text, different layout. If you want the plain built-in output, leave plugins off.

**markitdown-sample-plugin** exists to be copied. A plugin needs three things: a `DocumentConverter` subclass with `accepts()` and `convert()`, a module-level `__plugin_interface_version__ = 1` with a `register_converters(markitdown, **kwargs)` function, and an entry point in `pyproject.toml` under `markitdown.plugin`.

**Third-party plugins.** The README says to search GitHub for the topic `markitdown-plugin`. I did not install any of those. A plugin is ordinary Python that runs with your privileges the moment it loads, so each one deserves a read first. Happy to review specific ones.

## 5. The APIs

### Command line

| Flag | What it does |
|---|---|
| `-o, --output FILE` | Write to a file instead of stdout |
| `-x, --extension EXT` | Extension hint, useful when reading stdin |
| `-m, --mime-type TYPE` | MIME type hint |
| `-c, --charset CS` | Charset hint |
| `-d, --use-docintel` | Use Azure Document Intelligence |
| `-e, --endpoint URL` | Document Intelligence endpoint (or `MARKITDOWN_DOCINTEL_ENDPOINT`) |
| `--docintel-model-id ID` | Model, default `prebuilt-layout` |
| `--docintel-features LIST` | Comma-separated add-ons, or `none` |
| `--docintel-query-fields LIST` | Comma-separated field names (billable add-on) |
| `--use-cu` | Use Azure Content Understanding |
| `--cu-endpoint URL` | Content Understanding endpoint (or `MARKITDOWN_CU_ENDPOINT`) |
| `--cu-analyzer ID` | Analyzer ID, auto-picked by file type if omitted |
| `--cu-file-types LIST` | Only send these types to CU, for example `pdf,jpeg,mp4` |
| `-p, --use-plugins` | Load installed plugins |
| `--list-plugins` | List installed plugins |
| `--keep-data-uris` | Keep base64 images in the output (truncated by default) |
| `-v, --version` | Version |

### Python

```python
from markitdown import MarkItDown, StreamInfo

md = MarkItDown(enable_plugins=False)
result = md.convert("report.xlsx")
print(result.markdown)          # result.text_content returns the same string
```

Ways in:

| Method | Takes |
|---|---|
| `convert(source)` | A path, a `Path`, a URL string, a `requests.Response` or a binary stream. It works out which of the methods below to use. |
| `convert_local(path)` | A local file path only |
| `convert_stream(stream, stream_info=...)` | An open binary stream. Non-seekable streams get buffered in memory first. |
| `convert_uri(uri)` | `http:`, `https:`, `file:` or `data:` URIs |
| `convert_url(url)` | Older alias for `convert_uri` |
| `convert_response(response)` | A `requests.Response` you fetched yourself |
| `register_converter(converter, priority=...)` | Add your own converter |

Constructor options (anything you pass is also forwarded to plugins):

| Option | Purpose |
|---|---|
| `enable_builtins`, `enable_plugins` | Switch converter sets on or off |
| `archive_limits`, `pdf_limits` | Resource limits, see section 9 |
| `requests_session` | Your own `requests.Session` for URL fetching |
| `llm_client`, `llm_model`, `llm_prompt` | Image captioning (pptx and image files), and what the OCR plugin uses |
| `exiftool_path` | Path to `exiftool` for image and audio metadata (also `EXIFTOOL_PATH`) |
| `style_map` | Mammoth style map for Word files |
| `docintel_endpoint`, `docintel_credential`, `docintel_api_version`, `docintel_file_types`, `docintel_model_id`, `docintel_features`, `docintel_query_fields` | Azure Document Intelligence |
| `cu_endpoint`, `cu_credential`, `cu_analyzer_id`, `cu_file_types` | Azure Content Understanding |

Exceptions worth catching: `FileConversionException`, `UnsupportedFormatException`, `MissingDependencyException`, `ResourceLimitExceeded` and `ArchiveLimitExceeded`.

### Environment variables

| Variable | Used by |
|---|---|
| `AZURE_API_KEY` | Both Azure converters. If unset, they fall back to `DefaultAzureCredential`. |
| `MARKITDOWN_DOCINTEL_ENDPOINT` | CLI default for `-e` |
| `MARKITDOWN_CU_ENDPOINT` | CLI default for `--cu-endpoint` |
| `EXIFTOOL_PATH` | Where to find `exiftool` |
| `MARKITDOWN_ENABLE_PLUGINS` | MCP server only: `true`, `1` or `yes` loads plugins |

### MCP server

```bash
markitdown-mcp                                    # STDIO, the default
markitdown-mcp --http --host 127.0.0.1 --port 3001   # Streamable HTTP at /mcp and SSE at /sse
```

It exposes one tool, `convert_to_markdown(uri)`. The package also ships a Dockerfile, and the README shows a Claude Desktop config that runs it through `docker run --rm -i markitdown-mcp:latest`, with an optional `-v` mount for local files. I did not build either Docker image here.

### Docker (core)

```bash
docker build -t markitdown:latest .
docker run --rm -i markitdown:latest < ~/your-file.pdf > output.md
```

Not built here either.

## 6. Azure Document Intelligence

Sends the file to Azure's layout and OCR service and gets Markdown back. It's the better route for scanned PDFs and tables.

**Set up.** Create a Document Intelligence resource in the Azure portal (Microsoft has a how-to called "create a Document Intelligence resource"). You need its endpoint and either a key or a signed-in Azure identity.

```bash
export AZURE_API_KEY="<key>"
markitdown path-to-file.pdf -o document.md -d -e "<endpoint>"

# or set the endpoint once
export MARKITDOWN_DOCINTEL_ENDPOINT="<endpoint>"
markitdown path-to-file.pdf -o document.md -d
```

With no `AZURE_API_KEY`, it uses `DefaultAzureCredential` (az login, managed identity, environment credentials and so on), which is the safer choice.

**Model, add-ons and fields:**

```bash
markitdown document.pdf --use-docintel -e "<endpoint>" \
  --docintel-model-id prebuilt-layout \
  --docintel-features "ocrHighResolution,styleFont" \
  --docintel-query-fields "Title,Author"
```

- `--docintel-model-id` takes any prebuilt model (`prebuilt-layout` is the default, `prebuilt-invoice` and `prebuilt-receipt` are examples) or a custom model ID.
- No add-ons run by default. Choices are `barcodes`, `formulas`, `keyValuePairs`, `languages`, `ocrHighResolution` and `styleFont`. Per upstream, `formulas`, `ocrHighResolution` and `styleFont` cost extra, and query fields are priced separately again.
- Add-ons and query fields only apply to PDFs and images. For DOCX, PPTX, XLSX and HTML the converter sends none, even if you ask. I confirmed that in the code and with an offline check.
- Default file types: docx, pptx, xlsx, pdf, jpeg, png, bmp, tiff.

**Python:**

```python
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence.models import DocumentAnalysisFeature
from markitdown import MarkItDown

md = MarkItDown(
    docintel_endpoint="<endpoint>",
    docintel_credential=AzureKeyCredential("<key>"),   # omit to use AZURE_API_KEY or DefaultAzureCredential
    docintel_model_id="prebuilt-layout",
    docintel_features=[DocumentAnalysisFeature.OCR_HIGH_RESOLUTION],
    docintel_query_fields=["Title", "Author"],         # turns on the queryFields add-on for you
)
print(md.convert("test.pdf").markdown)
```

**What comes back.** Markdown, with Azure's HTML comments stripped out. If the model returns structured fields (invoices, receipts, custom models, query fields), they're added on top as YAML front matter:

```yaml
---
modelId: prebuilt-invoice
fields:
  Vendor: Contoso Ltd.
  Total: 1250.0
---
```

If Azure returns several documents, the front matter holds a `documents:` list instead, one `fields:` block each, in the order Azure sent them. Empty fields are dropped, and no front matter is written when everything is empty.

## 7. Azure Content Understanding

I read "azure core understanding" as Azure **Content Understanding** (CU), which is the other Azure service in the repo. Both converters sit on the `azure-core` SDK layer (credentials, HTTP pipeline, user agent), and `azure-identity` supplies `DefaultAzureCredential`.

CU is the only option here for video and a stronger one for audio. It can also pull structured fields out with prebuilt or custom analyzers.

```bash
export MARKITDOWN_CU_ENDPOINT="<endpoint>"
markitdown path-to-file.pdf --use-cu --cu-file-types pdf
```

```python
from markitdown import MarkItDown
from markitdown.converters import ContentUnderstandingFileType

md = MarkItDown(
    cu_endpoint="<endpoint>",
    cu_analyzer_id="my-invoice-analyzer",                    # optional custom analyzer
    cu_file_types=[ContentUnderstandingFileType.PDF],        # strongly recommended, see below
)
print(md.convert("invoice.pdf").markdown)
```

**Routing.** With no analyzer set, documents and images go to `prebuilt-documentSearch`, video to `prebuilt-videoSearch`, audio to `prebuilt-audioSearch`. If you set `cu_analyzer_id`, the converter checks what kind of analyzer it is once at start-up (one API call, skipped for well-known prebuilt names) and only uses it for compatible files. Everything else falls back to the defaults.

**Supported types.** Documents (pdf, docx, pptx, xlsx, html, txt, md, rtf, xml), email (eml, msg), images (jpeg, png, bmp, tiff, heif/heic), video (mp4, m4v, mov, avi, mkv, webm, flv, wmv) and audio (wav, mp3, m4a, flac, ogg, aac, wma).

**Cost trap.** CU is registered after the built-in converters, so it gets first pick, and by default it accepts every type above, including plain `.txt`, `.md`, `.html` and `.xml`. Turn it on without `cu_file_types` and even a text file becomes a billable Azure call. Always list the types you actually want.

CU needs `azure-ai-contentunderstanding>=1.2.0b3`, which is a **beta** release of the SDK (1.2.0b3 was installed). Pin it.

### Document Intelligence vs Content Understanding

| | Built-in | Document Intelligence | Content Understanding |
|---|---|---|---|
| Where it runs | Your machine | Azure | Azure |
| Structured fields | No | Yes, from the model or query fields | Yes, from analyzer fields |
| Custom models | No | `docintel_model_id` | `cu_analyzer_id` |
| Audio and video | Basic audio only | No | Yes |
| Cost | Free | Billed per call | Billed per call |

## 8. Tests and checks

Core, OCR, sample plugin and MCP suites were all run with `pytest` from each package folder. The README suggests `hatch test`, which builds fresh environments; I used the environment I'd already built. Commands are in [`scripts/run_checks.sh`](scripts/run_checks.sh).

| Check | Result |
|---|---|
| Core tests | 1352 passed, 2 failed, 16 skipped (168 s) |
| OCR plugin tests | 287 passed |
| Sample plugin tests | 2 passed |
| MCP tests | 21 passed |
| `pre-commit run --all-files` (black) | Passed |
| mypy (repo's own command) | 29 errors in 9 files |
| bandit | 38 Low, 0 Medium, 0 High |
| pip-audit, clean venv | No known vulnerabilities |
| Azure wiring check (my script, offline) | All checks behaved as expected |

**The 2 failed tests** are `test_markitdown_remote` in `tests/test_pdf.py` (it downloads a paper from arxiv.org) and `test_speech_transcription` in `tests/test_module_misc.py`. My sandbox's network blocks both arxiv.org and google.com, and the speech test's failure lines up with the blocked google.com connection. These look like environment failures, not code bugs, but I didn't re-run them on an open network.

**mypy.** These are upstream typing issues. Examples: the Azure import fallback in `_doc_intel_converter.py` redefines names for stand-in classes (lines 41 to 50), and some tests pass a `Path` where python-pptx expects a string or stream. Nothing here affects running the tool.

**bandit.** All 38 are Low severity: 22 uses of `assert` (stripped under `python -O`), 9 `try/except/pass`, 1 `try/except/continue`, 3 `subprocess` notes (the import and two calls, all in the exiftool helper), and 3 notes about importing standard library XML names (`xml.dom.minidom` in the RSS and EPUB converters, `xml.etree` in the OCR plugin). Those last three are harmless in every case I opened: the files import the standard library names only for types and error classes, and do the actual parsing through `defusedxml`.

**pip-audit.** Run in a clean virtual environment holding only these four packages plus `openai`: nothing found. Run against my whole sandbox it did flag `pypdf` 6.17.0 and `soupsieve` 2.9.2. `pypdf` isn't one of MarkItDown's dependencies, and the clean venv resolved `soupsieve` to 4.1.5. The practical lesson: if your own environment pins an old `soupsieve`, upgrade it.

**Azure wiring check.** `scripts/azure_offline_check.py` uses fake credentials and makes no network calls. It confirms both Azure converters register when given an endpoint, that OCR add-ons are dropped for Office files and kept for PDFs, and that the front matter builder handles one document, several documents, and a hostile string (`ok"` then a newline, `---`, `role: admin`, and a U+2028 line separator) by quoting and escaping it so it can't break out of its value. It does **not** prove anything about live Azure behaviour. I had no keys or endpoint, and the sandbox only allows package registries.

## 9. Security considerations

### What upstream tells you

- MarkItDown does file and network reads with the privileges of whatever process runs it, the same as `open()` or `requests.get()`.
- Don't hand it untrusted input. Validate paths, URI schemes and network destinations first, and block private, loopback, link-local and cloud metadata addresses.
- Call the narrowest method you can: `convert_local()` for files, or fetch it yourself and use `convert_response()` or `convert_stream()`. `convert()` is deliberately permissive.
- Image captioning, transcription, Document Intelligence and Content Understanding send your data to hosted services. Install only the extras you need for local-only work.
- The MCP server has no authentication and is meant for local, trusted agents.

### What I found reading the code

These are all things I saw in the source, not guesses. None is a bug upstream considers a vulnerability; they're the edges you need to know about.

1. **URL fetching has no timeout, no destination filter and follows redirects.** `convert_uri` runs `requests.Session.get(uri, stream=True)` (`_markitdown.py`, line 554) and nothing in the source sets a timeout. A slow or hostile server can hang the call, and an attacker-chosen URL can aim it at internal addresses (SSRF). If any part of a URI comes from outside, check it first, or pass a `requests_session` with a timeout, or fetch the content yourself.
2. **`file:` URIs and plain paths read anything the process can read.** UNC and Windows device paths are rejected, which is good, but `/etc/...` and your SSH keys are fair game. I confirmed a `file:///etc/hostname` read works. This is also exactly what the MCP tool exposes to an agent.
3. **Resource limits exist but are narrow.** Defaults for ZIP reading: 32 MiB per member, 128 MiB total, 10,000 entries, nesting depth 16, compression ratio 100. For PDFs: 128 MiB input, 100,000 characters per page, 2,000,000 characters total, 10,000,000 characters of output. The code's own notes say these do not bound CPU time, PDF stream decompression or total memory, and I only read the ZIP and PDF limit code, so I can't speak for the other formats. Run it in a container with memory and time limits, and tune `ArchiveLimits` and `PdfLimits` down for untrusted files.
4. **One `AZURE_API_KEY` feeds both Azure services.** If you enable Document Intelligence and Content Understanding with different keys, pass credentials explicitly in Python. The key goes to whatever endpoint you configure, so never build the endpoint from untrusted input.
5. **Prefer `DefaultAzureCredential` to a key in the environment.** Environment variables leak into child processes and logs far more easily than a managed identity does.
6. **Your documents leave the machine.** Document Intelligence uploads the whole file, Content Understanding too, and the OCR plugin and image captioning send images to your LLM provider. Check that is allowed for anything confidential, and note that Azure bills each call.
7. **Plugins run arbitrary code.** Loading is by entry point, so installing a package and passing `--use-plugins` is enough to run it. A plugin that crashes while registering is caught and only produces a warning, so a broken or malicious plugin doesn't always announce itself. Keep plugins off unless you need them, and read third-party ones first.
8. **Extracted text is untrusted.** The YAML front matter is built by hand and escapes quotes, newlines, control characters and Unicode line separators (my hostile-string test stayed inside its quoted value). But the whole point of the output is to feed an LLM, and a document can contain instructions aimed at that LLM. Treat Markdown from untrusted files as data, not commands.
9. **`exiftool` runs as a subprocess.** It uses an argument list with no shell (bandit's two subprocess notes), and the path comes from `EXIFTOOL_PATH` or well-known system folders. Make sure nobody else can set that variable.
10. **The MCP server.** It binds to `127.0.0.1` by default and prints a warning if you pick another interface. It has no login, so any local process or user can call it, and the one tool can read any file or URL the server can reach. Run it in a container, mount only the folder it needs, and never expose it beyond localhost.
11. **XML.** The RSS, EPUB and OCR-limit code parse with `defusedxml`. The Word pre-processor uses `defusedxml` plus an lxml parser with entity resolution and network access switched off, and the latest upstream commit moves the Word math code to `defusedxml` as well. That's a good sign, but I did not audit every converter's XML handling, so I can't say it holds everywhere.
12. **Supply chain.** `markitdown-ocr`, `markitdown-mcp` and the CU SDK are young or pre-release (alpha, or `b3`). Pin exact versions and re-run `pip-audit` regularly.

### A sensible hardened setup

- Virtual environment or container, non-root user, memory and time limits.
- Only the extras you need, not `[all]`, if the job is local-only.
- Plugins off unless required.
- Validate every path and URL yourself, then call `convert_local()` or `convert_stream()`.
- Tight `ArchiveLimits` and `PdfLimits`.
- `cu_file_types` set whenever CU is on.
- Managed identity in preference to keys.
- Pinned versions and a scheduled `pip-audit`.

## 10. Not done, and why

- **No live Azure calls.** No keys or endpoints, and the sandbox network is limited to package registries.
- **No third-party plugins installed.** Deliberate, see section 4.
- **Docker images not built.**
- **The two network tests** (arxiv.org and google.com) weren't re-run on an open network.
- **Upstream docs bug left alone.** The OCR README's `--llm-client` CLI example is wrong for this build. Worth reporting at github.com/microsoft/markitdown/issues.

## 11. Reproduce it

```bash
bash scripts/install.sh        # clone and install everything
bash scripts/run_checks.sh     # tests, pre-commit, mypy, bandit, pip-audit
python scripts/make_test_pdf.py /tmp/path-to-file.pdf
python scripts/azure_offline_check.py
```

Sources: [microsoft/markitdown](https://github.com/microsoft/markitdown) (README, `SECURITY.md`, package READMEs and source at commit 3ad018d).
