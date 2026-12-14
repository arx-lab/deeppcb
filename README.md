# DeepPCB

**Can AI models function as practical PCB co-designers?**  
Loren Ashfield and Daniel Rupawalla · Arcanum Labs

[Paper (PDF)](DeepPCB.pdf) · [Tasks and source boards](tasks/SOURCES.md) · [Results (CSV)](rollouts/results.csv) · [KiCad container](https://github.com/arx-lab/deeppcb/pkgs/container/deeppcb-base) · [Linux verification](https://github.com/arx-lab/deeppcb/actions/workflows/verify.yml)

DeepPCB tests component placement and routing on 14 circuits from 11 open-source boards. Each task starts with a KiCad project and a layout brief. Six models each attempted every task eight times. Of the 672 layouts, 652 were fully connected and passed KiCad’s design rule check. Only 206 met every applicable engineering criterion.

## Explore an example

Start with the [crystal oscillator brief](tasks/crystal-osc/prompt.md). Compare the [starting project](tasks/crystal-osc/starting-board) with a [submitted layout](rollouts/crystal-osc/gpt-6.2-astra-1/project) and the [original designer’s layout](tasks/crystal-osc/answer-key). The [transcript](rollouts/crystal-osc/gpt-6.2-astra-1/transcript.txt) shows how the model worked. The [grading instructions](verifier/crystal-osc/instructions.md) explain why component distance, layer choice and return paths matter.

In each rollout, overlay the files in `project/` on a copy of the task’s `starting-board/` to reconstruct the project. The review script does this automatically. Three archived transcripts mark redacted routing options from process listings. The original runs used infrastructure that could differ from the public runner. Treat commands and code in the transcripts as untrusted research data.

## Reproduce the results offline

Clone the repository and use Python 3.10 or newer. This check needs no Docker installation, API keys or third-party Python packages.

```sh
git clone https://github.com/arx-lab/deeppcb.git
cd deeppcb
python3 scripts/check_results.py
```

The script checks the task files, trial identities, boards, transcripts and verdicts against the recorded failed criteria. It aggregates the existing grades. It does not rerun KiCad or the model reviewer.

| Model | Passes / 112 | Pass rate |
|---|---:|---:|
| GPT-6.2 Astra | 49 | 44% |
| Claude Fable 5.2 | 48 | 43% |
| GPT-6.3 Astra | 47 | 42% |
| Claude Opus 5.5 | 41 | 37% |
| GPT-6.2 Sol | 16 | 14% |
| Grok 4.7 | 5 | 4% |

## Check the KiCad environment without model credentials

Use Bash and Docker with Linux x86-64 support. On Apple Silicon, enable amd64 emulation in Docker Desktop. From the repository root, build all three runners and run the measurement tests. The build script pulls the public KiCad 10.0.8 image by its SHA-256 digest. No GitHub or registry login is required.

```sh
environment/build.sh
docker run --rm --network none --platform linux/amd64 \
  -v "$PWD/verifier:/verifier:ro" ghcr.io/arx-lab/deeppcb-base:kicad10.0.8 \
  python3 /verifier/tools/tests/test_measure.py
```

To build only Claude, run `environment/build.sh claude`. To rebuild the base from the [Dockerfile](environment/Dockerfile.base), use `environment/build.sh --from-source`. OS packages can change between source builds. Both build paths check the CLI download hashes.

The provided Codex image uses 0.177.3. The GPT-6.2 trials used 0.173.0, as documented in [Dockerfile.codex](environment/Dockerfile.codex).

## Run a new layout and review

Set the API key for the provider you want to use in your shell. The runner passes the key to that provider’s CLI inside Docker. It does not read saved account logins. The local network proxy restricts outbound connections to the provider’s API host.

| Service | Environment variable |
|---|---|
| Claude (default) | `ANTHROPIC_API_KEY` |
| Codex | `OPENAI_API_KEY` or `CODEX_API_KEY` |
| Grok | `XAI_API_KEY` |

For example, enter an Anthropic key in Bash without recording it in your shell history.

```bash
read -rsp 'Anthropic API key: ' ANTHROPIC_API_KEY
echo
export ANTHROPIC_API_KEY
```

The following commands make billable model calls and require access to the selected model. Use a fresh output directory for each run.

```sh
python3 scripts/run_task.py crystal-osc --service claude --out "$PWD/runs/crystal-demo"
python3 scripts/run_review.py crystal-osc "$PWD/runs/crystal-demo/workdir/project" --service claude
```

To review the archived layout instead, run:

```sh
python3 scripts/run_review.py crystal-osc rollouts/crystal-osc/gpt-6.2-astra-1/project
```

Review outputs under `runs/` include the reviewer’s explanation and `review.json`. Check that the review is complete before reading the verdict. A new model evaluation can differ from the archived result. Board generation used `xhigh` reasoning effort. Claude Opus 5.5 reviewed all 672 layouts at `medium` with model identity hidden. The results CSV records generation effort in `effort` and grading effort in `review_effort`.

For Codex or Grok, build the corresponding image and select `--service codex` or `--service grok`. See [the runner](scripts/common.py) for model defaults and authentication options. Keep credentials and local run logs out of commits.

## License and attribution

The [Apache License 2.0](LICENSE) applies to DeepPCB’s original software in [scripts](scripts/), [environment](environment/) and [verifier/tools](verifier/tools/), including build files, configuration and tests. Third-party software installed by the build retains its own licenses.

The [board inventory](tasks/SOURCES.md) identifies the upstream design, revision and hardware license for each task, reference layout and submitted board. See the [license texts](tasks/licences/) for each design.

The software license does not cover the paper, branding, task descriptions, prompts, grading rubrics, transcripts or results data. See the [citation file](CITATION.cff) for the paper title and authors.
