# Spec-Driven Development

Every feature of the portal is described by one specification in `specs/`, written before the code
and kept true after it. A contributor reads the specification to learn what a feature does and why,
and changes it in the same pull request as the code that changes the feature.

## One specification per feature

A feature is a directory, `specs/NNN-slug/`, numbered in the order the features were specified
(`specs/012-developing-the-portal/` is a complete example). Its `spec.md` carries the feature's
identifier, `FS-NNN`, in its title, and has these parts in this order:

1. **Title and `Serves` line.** `# FS-NNN: Title`, then the project goals the feature serves.
2. **An opening paragraph.** What the feature gives a user or a developer, in plain words.
3. **User stories.** Each one is `### US-n — A person does something`, followed by **Acceptance
   scenarios**: numbered Given / When / Then sentences that a test could assert. A story that is
   built carries the mark `— **delivered**` after its title.
4. **Behaviour.** What the feature does, by topic, where the stories do not say it.
5. **Decisions.** The choices that shaped the feature, each in one line, with the full reasoning and
   the alternatives that were rejected in `decisions.md` beside the specification.
6. **Out of scope.** What a reader might expect here and will find in another feature, or nowhere.
7. **Code.** The files that implement the feature.

`research.md` and `decisions.md` sit beside `spec.md` when the feature needed them. A specification
has no requirement or success-criterion numbers and no separate plan or task files: the stories and
their scenarios are the list of what is built.

## Working with a specification

1. **Specify.** For a new feature, write `spec.md` from the user's point of view: the stories and
   their scenarios come first, then the behaviour, decisions and scope. Check it against
   [`CONSTITUTION.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/main/CONSTITUTION.md), the
   project's engineering standards, and against the goals in `GOALS.md`.
2. **Build story by story.** Write the tests from a story's acceptance scenarios, then the code. Run
   the tests, the linter and `python manage.py check` between stories.
3. **Keep the specification true.** A change to what a feature does edits its specification in the
   same pull request. Mark a story `— **delivered**` when it is built.
4. **Update the documentation.** The [Feature Documentation Checklist](./feature-documentation-checklist.md)
   lists the pages a feature touches.
5. **Open the pull request.** It is ready to merge when the tests and checks pass, the
   documentation matches the code and the specification describes what the code does.

A fix that adds no new way of working with the portal needs no new specification. It edits the
specification that describes the behaviour, if there is one.

## Why one file per feature

- A reader learns a feature from one place, in the order a user meets it.
- The scenarios are the acceptance tests in sentences, so a reviewer can check the tests against them.
- A specification that is edited with the code cannot describe an earlier version of the feature.

## See also

- [Feature Documentation Checklist](./feature-documentation-checklist.md): the documentation a feature needs.
- [Documentation Conventions](./documentation-conventions.md): where files go and how they are written.
- [Constitution](../constitution/index.md): the governance principles behind the standards.
- [Code documentation standard](../contributing/standards/code-documentation.md): what docstrings say.
