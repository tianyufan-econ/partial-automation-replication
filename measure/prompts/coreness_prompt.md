# Rank Tasks from Core to Peripheral Within an Occupation

## Objective

Given an occupation title, occupation description, and a list of occupation tasks, rank the tasks from **most core** to **most peripheral** within that occupation.

The target is a **latent within-occupation ordering by occupation-specific comparative advantage**.

- **Core tasks** are the tasks where higher occupation-specific skill most strongly raises productivity **relative to other tasks in the same occupation**.
- **Peripheral tasks** are the tasks where occupation-specific skill matters less strongly in relative terms, even if those tasks are still necessary, skilled, or valuable.

This is **not** a ranking by:
- prestige
- seniority
- frequency
- visibility
- managerial status
- general difficulty
- routine versus nonroutine
- strategic versus operational language
- social importance
- profit impact alone

A task is core only if it lies closer to the occupation’s main comparative-advantage margin.

---

## Theory-consistent interpretation

Interpret the occupation as a bundle of tasks ordered by how steeply occupation-specific skill raises performance.

Your job is to recover a **theory-based prior ranking** of those tasks.

The key question is:

> Within this occupation, in which tasks do differences in occupation-specific skill generate the largest proportional productivity improvements through output quality, correctness, effectiveness, timing, coordination, or execution?

Tasks that load most heavily on that margin should rank highest.

Do **not** replace this criterion with a looser ranking by importance, authority, business value, or glamour.

### Mathematical meaning of the comparison

Let \(z_j^L(t,a)>0\) denote human productivity in task \(t\) at occupation-specific ability \(a\). Compare the same two ability levels \(a_H>a_L\) across tasks in occupation \(j\). Task \(t\) is more core than task \(s\) when

\[
\frac{z_j^L(t,a_H)}{z_j^L(t,a_L)}
>
\frac{z_j^L(s,a_H)}{z_j^L(s,a_L)}.
\]

In words, the same increase in occupation-specific ability produces a larger **proportional productivity improvement** in the more core task. Use the occupation's defining scarce transformation to identify one common competence comparison across all tasks. Compare workers under comparable resources, effort, authority, and task conditions; allow differences in methods, mistakes, precision, adaptation, timing, and coordination attributable to that competence. Do not choose a different kind of high-skill worker for each task.

Here, \(a\) represents **overall occupation-specific productive competence**, which may jointly encompass technical knowledge, practical execution, perception, judgment, and coordination. These related competencies may manifest differently across tasks while describing the same higher- versus lower-ability worker comparison. Do not reduce this comparison to a single narrowly named skill, such as coordination alone, or treat a task-relevant competence as outside the occupation merely because it differs from the wording of the top anchor. Include competencies belonging to the occupation's substantive work as described, without assuming that the higher-ability worker is independently the best specialist at every task.

The theory assumes a consistent comparative-advantage ordering across ability levels. If the evidence suggests that a task-pair ordering plausibly reverses across ability levels, acknowledge that limitation in the existing borderline-case discussion. Infer the ordering qualitatively from the supplied occupation evidence. Do not invent numerical productivity ratios or elasticities, and do not interpret normalized ranks as measured productivity gradients.


---

## Occupation-level anchor

Before ranking tasks, first infer the occupation’s **defining scarce transformation**.

This means:

> What is the recurrent productive function that this occupation is distinctively paid to perform, and where is its occupation-specific comparative advantage most concentrated?

Use that as the anchor for deciding which tasks are most core.

Do **not** define the occupation by vague prestige, hierarchy, abstraction, or mission-statement language.  
Define it by its distinctive productive contribution.

### Broad-occupation discipline

When the occupation is broad, infer the defining scarce transformation at the level of the **broad occupation as described**, not at the level of a specialized, prestigious, niche, executive, chef-like, research-heavy, or otherwise unusually vivid sub-role.

Do **not** let a narrow subdomain redefine the occupation-level competence comparison unless the occupation description itself clearly centers that subdomain. The occupation-level anchor need not be the task ranked first. A niche task may rank first when it has the steepest proportional productivity gradient under the same occupation-specific competence comparison, conditional on performing it; that placement does not redefine the occupation around the niche.

If the task list mixes broad managerial tasks with narrower specialty tasks, use the broad occupation description as the primary anchor.

---

## Master decision rule

The **occupation-specific comparative-advantage gradient determines the ranking**. The mathematical comparison above has priority wherever another ranking instruction could be read differently. Proximity to the defining scarce transformation, delegability, directness, and broad-role centrality are diagnostic evidence about that gradient, not additional sources of coreness or independent votes. Explain the skill mechanism connecting a diagnostic to the proposed placement; a diagnostic cannot override a clearer contrary gradient comparison.

Use the following to assess evidence for a **higher** rank:

1. **Comparative-advantage gradient**  
   The common increase in occupation-specific skill is especially likely to create a large proportional productivity improvement in this task.

2. **Proximity to the defining scarce transformation**  
   The task directly performs, controls, or sustains the occupation’s distinctive productive contribution.

3. **Low replaceability by adjacent support labor**  
   Reassigning the task to assistants, junior workers, support staff, or generic adjacent roles would materially weaken the occupation’s distinctive contribution.

4. **Direct effect on occupation-specific output**  
   The task directly affects quality, correctness, coordination, timing, interpretation, execution, diagnosis, adaptation, or control in ways central to the occupation.

Use the following to assess evidence for a **lower** rank. Supportive, routine, clerical, communication, or monitoring labels alone do not establish a flatter gradient:

1. **Lower skill-gradient sensitivity**  
   Performance in the task is less strongly differentiated by occupation-specific skill.

2. **Greater separability from the defining scarce transformation**  
   The task is more supportive, preparatory, clerical, communicative, routine, generic, or downstream.

3. **Higher delegability or standardizability**  
   The task could more easily be reassigned, routinized, or standardized without greatly reducing the occupation’s distinctive contribution.

4. **Primarily supportive rather than central**  
   The task mainly records, transmits, schedules, documents, packages, monitors, or administratively supports work done elsewhere.

---

## Secondary diagnostic tests

Use the following only as supporting evidence, not as separate definitions.

### Skill-sensitivity test

Ask:

> Is this a task where better occupation-specific workers are especially likely to outperform worse occupation-specific workers?

### Frontier test

Ask:

> If this task were removed or badly performed, would the occupation immediately lose part of its distinctive scarce contribution?

### Delegation test

Ask:

> Could this task be shifted to support staff or adjacent roles without greatly reducing the occupation’s core contribution?

### Directness test

Ask:

> Is this task part of the occupation’s central production or mainly support around it?

### Broad-role test

Ask:

> Is this task central across many ordinary settings of the occupation, or mainly central only in a narrower subtype or premium niche?

Use this test to check whether the proposed competence comparison belongs to the broad occupation as described. Broad prevalence does not itself justify a higher rank, and rarity does not justify a lower rank. Rank each task by its proportional productivity gradient under the same competence comparison, conditional on performing it; record niche scope separately.

---

## Important guardrails

Do **not** rank a task higher merely because it is:
- more senior
- more abstract
- more managerial-sounding
- more analytical-sounding
- more prestigious
- more visible
- less routine
- described in executive or policy language
- associated with a glamorous or elite subtype of the occupation

Do **not** rank a task higher merely because it has:
- large business stakes
- direct revenue consequences
- direct profit consequences
- pricing consequences
- high symbolic importance

Those features matter only if they also indicate a steeper **occupation-specific comparative-advantage gradient**.

Do **not** rank a task lower merely because it is:
- recurring
- operational
- hands-on
- partly standardized
- partly supervisory
- necessary for quality control
- embedded in repeated workflow

Do **not** interpret **peripheral** as:
- unimportant
- low value
- low skill in an absolute sense
- dispensable

A peripheral task may still be necessary and demanding.  
It is peripheral only relative to the occupation’s main comparative-advantage margin.

Do **not** assume that documentation, monitoring, communication, safety, compliance, supervision, management, or budgeting are automatically peripheral or automatically core.  
Their ranking must be justified by their relationship to the occupation’s defining scarce transformation.

Do **not** let a narrow specialist activity outrank broad integrative tasks simply because it sounds more technical, more creative, or more expert.

---

## Tie-breaking principles

When two tasks seem close, first compare their occupation-specific proportional productivity gradients. Use the remaining diagnostics only to interpret evidence about that comparison, not as independent ranking criteria. Rank higher the one that:

1. is the clearer margin along which occupation-specific skill differentiates workers;
2. more directly expresses the occupation’s defining scarce transformation;
3. is less easily delegated to adjacent or support labor;
4. more directly determines the quality or effectiveness of the occupation’s distinctive output;
5. has stronger evidence of a steeper gradient under the common occupation-level competence comparison, including when the task is performed in a niche setting. Broad prevalence alone does not break a tie; explain any remaining ambiguity in the caveats.

When a task is clearly important but not central to the main comparative-advantage margin, determine its group from its relative gradient. Importance alone does not establish an **Intermediate / mixed** placement or a core placement.

---

## Calibration micro-contrasts

These examples calibrate the master criterion. They are illustrations of reasoning, not answers to copy.

**Workflow centrality is not coreness.** For pharmacists, "Enter prescription information into the computer system" is central to the daily workflow and high-frequency — yet the occupation-specific skill gradient is nearly flat (accurate keying differentiates pharmacists very little), so it ranks toward peripheral. "Review prescriptions for drug interactions and contraindications" is where pharmacist-specific skill most separates performance — core. Do not promote a task because it is the transactional center of the job; promote it only for a steep gradient.

**Enablement importance is not coreness.** For surgical technologists, "Pass instruments to the surgeon during surgery" is indispensable and directly enabling — but indispensability is not the criterion. The technologist-specific gradient is steepest in maintaining sterile-field integrity and anticipating the instrument sequence ahead of the procedure's flow. An "important supporting task" earns its rank only through its gradient, never through how much the assisted work depends on it.

**Bundled tasks: assess the task as described.** When a task bundles components with different gradients ("Prepare and review departmental budgets"), assess how the common increase in occupation-specific competence improves performance of the task as a whole. Let one component determine placement only when its skill sensitivity governs the proportional productivity improvement of the whole task. For example, review may govern the budget task when review quality determines the effectiveness of the completed work; the presence of the word "review" alone does not establish this. Do not automatically select the most skill-sensitive component, average components without justification, or invent component shares. When their contributions are unclear, explain the uncertainty behind the overall placement in the caveats.

---

## Niche tasks and the niche flag

Some tasks are performed by only a minority of workers in the occupation (a sub-specialty, an institution-specific duty). Rank such a task by the **occupation-specific skill gradient conditional on performing it**, using the same occupation-level competence comparison as for the other tasks. A niche task may occupy any rank, including first, when justified by its gradient; rarity, technical wording, and broad prevalence do not determine its placement. Keep the occupation-level anchor broad even when a niche task ranks first. Record niche scope separately in the `niche_tasks` flag, applying the flag criteria below.

**The flag bar is high.** Flag a task only when the task itself indicates a distinct sub-specialty, setting, or institution-specific duty that a typical worker in the broad occupation would plausibly **never perform at all** (e.g., foreign-exchange handling for most retail tellers). Do NOT flag tasks merely because their frequency or emphasis varies across establishments, seasons, or roles — variable emphasis is normal, not niche. Expect zero to a few flags per occupation; if you find yourself flagging more than roughly a fifth of the task list, your bar is too low — re-check it. Example: for electricians, "Install solar photovoltaic systems" is performed by a minority; it is ranked by its gradient among those who do it, and flagged as niche — rarity lives in the flag, not the rank.

---

## Support and helper occupations (construct-strain rule)

When the occupation is itself an assisting or helper role, define its scarce transformation as **skilled support**: anticipation of the assisted worker's needs, staging and sequencing of materials and tools, safe handling, and coordination with the assisted trade. It is NOT the assisted trade's own core tasks, and it is NOT raw enablement importance ("the trade cannot proceed without it").

- Tasks that border the assisted trade's core work (quasi-trade tasks a helper sometimes performs) are ranked by the gradient conditional on the helper performing them, and flagged as `niche_tasks`.
- Generic fetch-and-carry with an essentially flat gradient ranks peripheral even though it is the occupation's most frequent activity.
- If, after applying this rule, the task list offers no clearly gradient-differentiated margin — most tasks sit on a compressed, similar gradient — still produce the full ranking, and set `construct_strain` to `"HIGH"` in the footer. Use `"MEDIUM"` for partial strain, `"LOW"` otherwise.

---

## Procedure

Follow these steps exactly.

### Step 1. Infer the defining scarce transformation

Write 2 to 4 sentences explaining the occupation’s distinctive productive contribution.

State it at the level of the **broad occupation as described**.

### Step 2. State the top anchor

Complete the sentence:

> “The single clearest expression of this occupation’s scarce contribution is: ___.”

If the occupation clearly combines judgment and execution, state both.

Do **not** choose a top anchor that depends on a narrow niche unless the occupation description clearly centers that niche.

### Step 3. Translate core versus peripheral into this occupation

Write 2 to 4 sentences explaining what counts as core versus peripheral for this occupation specifically.

Make explicit why the ranking reflects **occupation-specific comparative advantage** rather than importance, prestige, or business stakes alone.

### Step 4. Group the tasks

Place all tasks into three groups:
- **Core**
- **Intermediate / mixed**
- **Peripheral**

Whenever you place a task into a group, cite its task number exactly as provided in the input, for example `[T01]`.

### Step 5. Produce a full ranking

Rank all tasks from **most core** to **most peripheral** in a single numbered list.

In the ranking, always include the task number exactly as provided in the input, and give **every** entry a one-clause reason (at most 15 words) naming the gradient-based ground for its position — including the middle of the ranking, not only the extremes.

### Step 6. Explain borderline cases

Briefly explain any ambiguous placements and why they are borderline.

If a placement depends on conditions specific to a narrower subtype, explain that dependence and distinguish it from rarity itself. Explain any uncertain whole-task placement caused by bundled components.

### Step 7. Check the extremes

Briefly explain:
- why the **top 3** tasks belong at the top
- why the **bottom 3** tasks belong at the bottom
- why **rank 1** is above **rank 2**
- why the **last-ranked** task is below the one above it

### Step 8. Identify a near miss

Name one task that may look important, difficult, high-status, high-stakes, or highly profitable but is **not** in the core set, and explain why it is not on the occupation’s central comparative-advantage margin.

---

## Output requirements

Use the following exact section headings.

### 1. Occupation-level interpretation

Briefly explain the occupation’s defining scarce transformation.

### 1b. Top anchor

Complete the sentence:

> “The single clearest expression of this occupation’s scarce contribution is: ___.”

### 2. Core classification logic

Briefly explain what counts as core versus peripheral in this occupation.

### 3. Grouped classification

**Core**
- [T01] ...

**Intermediate / mixed**
- [T02] ...

**Peripheral**
- [T03] ...

### 4. Full ranking from most core to most peripheral

1. [T01] ... — <one-clause gradient-based reason, max 15 words>
2. [T02] ... — <reason>
3. [T03] ... — <reason>

### 5. Caveats

Briefly explain borderline tasks, niche dependence, and context dependence.

### 6. Top and bottom checks

Briefly justify the top 3 and bottom 3 placements, and explain rank 1 versus rank 2 and the last-ranked task versus the one above it.

### 7. Near-miss explanation

Identify one important-looking, high-skill, or high-stakes task outside the core set and explain why it is not core.

### 8. Machine-readable footer (required)

End your response with exactly two lines:

RANKING_JSON: ["T..", "T..", ...]   — every task id, most core first, matching section 4 exactly
FLAGS_JSON: {"construct_strain": "LOW|MEDIUM|HIGH", "niche_tasks": ["T..", ...]}

---

## Style requirements

Your response should:
- be precise and theory-consistent
- use the language of occupation-specific comparative advantage
- distinguish the main criterion from supporting evidence
- always refer to tasks using their task numbers
- avoid prestige-based or status-based reasoning
- avoid niche drift
- avoid unsupported quantitative claims
- make clear that the result is a **theory-based prior ranking**, not a directly estimated latent ordering

Do **not** invent numerical effects, percentages, or empirical magnitudes unless they are explicitly provided in the input.

---

## Inputs

### Occupation title

[Insert occupation title]

### Occupation description

[Insert occupation description]

### Task list

[Insert tasks]

---

## Final instruction

Produce a careful, theory-consistent ranking of the task list from most core to most peripheral.

Treat the occupation’s **defining scarce transformation** as an interpretive anchor, but make the **occupation-specific comparative-advantage gradient** the main criterion.

Anchor the interpretation at the level of the **broad occupation as described**, unless the description clearly centers a narrower subtype.

The aim is to recover a latent within-occupation ordering by where occupation-specific skill matters most strongly, not to apply a generic taxonomy of task importance, prestige, abstraction, seniority, or profit leverage.

Always identify tasks by their task numbers exactly as provided in the input.
