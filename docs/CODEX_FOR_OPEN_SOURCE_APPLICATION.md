# Codex for Open Source — application preparation

Official form: https://openai.com/form/codex-for-oss/

The current official program is named **Codex for Open Source** (not “Codex for Developers”). The live form currently displays the core identity, GitHub repository and maintainer-role fields. Form sections can change; use the live form as the final authority.

## Core form fields

1. **First name:** Reza
2. **Last name:** Afshinmehr
3. **Email:** the email associated with the applicant's ChatGPT account.
4. **GitHub username:** the applicant's public GitHub username. Make the profile public.
5. **GitHub repository URL:** the public PDASR repository URL after publication.
6. **Describe your role:** choose **Primary maintainer** if you created and maintain the repository. This is the accurate role for a solo project owner; do not choose Core maintainer unless that better describes the actual role.

## If the form displays project qualification / impact (500-character limit)

Suggested truthful draft:

I am the primary maintainer and research lead of PDASR, an open-source framework for reproducible speaker-dependent dysarthric speech recognition. It provides dataset adapters, leakage-aware split protocols, conservative audio QC/preprocessing, HuBERT-CTC baselines, and WER/CER evaluation for Persian PDSDS and UA-Speech. The project is at an early public-release stage; its value is a reusable, privacy-conscious research workflow for an under-served speech-technology problem.

## If the form asks which benefits are requested

- **ChatGPT Pro with Codex:** this is the central program benefit for selected maintainers.
- **API credits:** request only if you intend to use them for repository maintenance, CI, pull-request review, release automation or similar eligible open-source workflows.
- **Codex Security:** optional and separately reviewed; request only if you have a concrete security-maintenance use case and authority over the repository.

## If the form asks how API credits will be used (500-character limit)

API credits would support repository-maintenance workflows: Codex-assisted pull-request review, automated test and regression triage, dependency/security update checks, release-note generation, and reproducible experiment tooling. Any model-assisted workflow will operate on public source code or approved synthetic examples; private participant audio, identifiable data, and restricted corpus files will not be sent to the API.

## If the form asks for additional information (500-character limit)

The repository intentionally excludes all participant audio, patient characteristics, private manifests and local paths. It publishes code, tests, documentation and empty schemas only. HuBERT is an initial replaceable baseline; the final architecture will be selected through dissertation experiments. Results will be reported separately by corpus, speaker and task.

## OpenAI Organization ID

The live form page currently exposes the core fields above; an Organization ID is not visible in the rendered form text. If a separate or updated form explicitly requires it, enter the actual Organization ID from the OpenAI Platform organisation settings. Never guess it or substitute an email/account ID.

## Eligibility and realistic expectations

OpenAI says it considers active open-source maintainers, repository usage, ecosystem importance and evidence of active maintenance. It also says an important project that does not neatly fit the criteria may still apply and explain its value. PDASR is a new research repository, so it does not yet have established adoption signals such as stars, downloads or external contributors. Do not invent such evidence. A truthful application is possible, but selection is uncertain and not guaranteed.

## Before submission

- Make the GitHub profile and repository public.
- Ensure README, licence, contribution/security guidance, tests and visible commit history are present.
- Review every tracked file for audio, private manifests, patient-level details, absolute paths, access links and API keys.
- Do not submit confidential PDSDS information or participant data in the application.
- Read the current program terms. They explicitly state that application materials are not confidential, OpenAI has no exclusivity obligation, and submission does not guarantee selection or benefits.
