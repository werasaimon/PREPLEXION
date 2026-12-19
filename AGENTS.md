# Repository Guidelines

## Project Structure

- Start with `README.md` for the project overview, questions for reviewers, and status of the claims.
- Use `PREPLEXION_hypothesis_strict.md` as the authority for definitions, proofs, and open hypotheses H1–H4.
- Edit `PREPLEXION_hypothesis.md` for the general audience. Its diagrams use Mermaid, and its seven PNG illustrations live in `img/`.

## Mathematical Review

Compare statements by meaning across the manuscripts. For example, H1 concerns a universal seed in the strict version and learning in the illustrated version. When citing a hypothesis, include the manuscript and section.

When changing an assumption, trace its effects through the proofs, the strict version’s **Статус** table, and the README. Distinguish results proved here, results from the literature, open conjectures, and speculation. Label illustrative curves as models and cite sources for empirical claims.

## Markdown & Asset Style

Write manuscript prose in Russian using UTF-8. Preserve each file’s line endings. Use numbered `##` sections, `###` subsections, and four spaces for nested Mermaid statements. Write inline math as `$...$` and place display delimiters `$$` on separate lines.

Follow the two-digit prefix and underscore naming pattern in `img/02_glider.png`. Use relative paths and descriptive Russian alt text.

## Local Checks

There is no build step, configured linter, or automated test suite. Run these checks from the repository root using ripgrep and `file`.

```sh
rg -n 'H[1-5]' README.md PREPLEXION*.md
rg -o 'img/[[:alnum:]_]+\.png' PREPLEXION_hypothesis.md | xargs file
```

Review the first command’s matches for inconsistent references. Confirm that each line from the second reports PNG image data. Preview changes in GitHub or Obsidian and check equations, diagrams, and table-of-contents links.

## Commits & Pull Requests

Local Git history was unavailable. A suggested commit subject is `Уточнить условие шума в определении 2`. In a pull request, identify the affected sections, explain any change to a claim’s status, and list checks performed. Link related issues or references and include a rendered preview for visual changes.
