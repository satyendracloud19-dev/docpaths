# DocPaths

Catch broken links after moving a guide or renaming an image. DocPaths checks relative links in Markdown files offline and suggests a nearby filename when it finds a typo.

## Try it

Use Python 3.9 or newer. No packages or API keys are required.

```sh
python3 docpaths.py .
python3 docpaths.py --json docs
```

For a reproducible example, run these commands from the repository root on macOS or Linux.

```sh
demo=$(mktemp -d)
touch "$demo/guide.md"
echo '[Start here](gude.md)' > "$demo/README.md"
python3 docpaths.py "$demo"
```

Expected output

```text
README.md:1: missing gude.md (try guide.md)
1 broken link(s)
```

Change the link to guide.md and run the check again. A clean scan exits with 0, findings with 1 and input errors with 2. Use the repository root as the scan directory to allow links between folders. Paths outside it are flagged.

## Scope

Scans UTF-8 .md files for single-line inline links and images. Resolves paths relative to each document, decodes URL escapes and ignores query strings and fragments. Skips fenced examples, simple inline code, web URLs and site-root paths.

This is a lightweight parser. Reference links, nested parentheses, complex code spans and heading validation are outside its scope. Filename suggestions are approximate and never applied automatically.

## Contributing

Run `python3 -m unittest -v` before opening a pull request. For parser changes, include a minimal Markdown example and a regression test in [the test suite](test_docpaths.py).

## License

MIT. See [LICENSE](LICENSE).
