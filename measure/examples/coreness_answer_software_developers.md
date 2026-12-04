### 1. Occupation-level interpretation

Software developers convert user needs and technical constraints into working software: they devise a design that will meet the requirement, realize it in code, and change existing systems so that they stay correct, performant, and compatible. The scarce contribution is the joint act of design judgment and technical construction, applying computer science and engineering methods so that the resulting system behaves as intended under real constraints. Occupation-specific competence shows up as better architectures, fewer and more quickly located defects, sounder feasibility judgments, and software that performs and can be maintained. This is a theory-based prior about where that competence matters most, not a measured ordering.

### 1b. Top anchor

> “The single clearest expression of this occupation’s scarce contribution is: designing and building software systems that correctly and efficiently meet analyzed user needs, and modifying existing software to correct, adapt, and improve it.”

### 2. Core classification logic

Core tasks are those in which the same increase in software design-and-development competence yields the largest proportional improvement in output: designing and constructing systems, diagnosing and correcting existing code, judging what is feasible, and establishing how correctness will be validated. Peripheral tasks are those in which that competence differentiates performance much less, because the work mainly gathers inputs, transmits status, coordinates rollout, observes running equipment, or instructs users. The ordering reflects occupation-specific comparative advantage, not importance: installation, reporting, and user training are necessary, and supervision carries authority, but a stronger developer outperforms a weaker one far less in those tasks than in design, construction, and debugging.

### 3. Grouped classification

**Core**
- [T07] Design, develop and modify software systems, using scientific analysis and mathematical models to predict and measure outcomes and consequences of design.
- [T10] Modify existing software to correct errors, adapt it to new hardware, or upgrade interfaces and improve performance.
- [T02] Analyze user needs and software requirements to determine feasibility of design within time and cost constraints.
- [T09] Develop or direct software system testing or validation procedures, programming, or documentation.
- [T04] Confer with systems analysts, engineers, programmers and others to design systems and to obtain information on project limitations and capabilities, performance requirements and interfaces.

**Intermediate / mixed**
- [T01] Analyze information to determine, recommend, and plan installation of a new system or modification of an existing system.
- [T08] Determine system performance standards.
- [T12] Obtain and evaluate information on factors such as reporting formats required, costs, or security needs to determine hardware configuration.
- [T14] Store, retrieve, and manipulate data for analysis of system capabilities and requirements.
- [T05] Consult with customers or other departments on project status, proposals, or technical issues, such as software system design or maintenance.
- [T15] Supervise and assign work to programmers, designers, technologists, technicians, or other engineering or scientific personnel.
- [T16] Supervise the work of programmers, technologists and technicians and other engineering and scientific personnel.

**Peripheral**
- [T03] Confer with data processing or project managers to obtain information on limitations or capabilities for data processing projects.
- [T06] Coordinate installation of software system.
- [T11] Monitor functioning of equipment to ensure system operates in conformance with specifications.
- [T13] Prepare reports or correspondence concerning project specifications, activities, or status.
- [T17] Train users to use new or modified equipment.

### 4. Full ranking from most core to most peripheral

1. [T07] Design, develop and modify software systems, using scientific analysis and mathematical models to predict and measure outcomes and consequences of design. — directly performs design and construction, where developer skill differentiates output most steeply
2. [T10] Modify existing software to correct errors, adapt it to new hardware, or upgrade interfaces and improve performance. — diagnosing defects and improving performance in existing code sharply separates strong from weak developers
3. [T02] Analyze user needs and software requirements to determine feasibility of design within time and cost constraints. — feasibility judgment requires foresight about design difficulty; skill strongly improves its accuracy
4. [T09] Develop or direct software system testing or validation procedures, programming, or documentation. — validation design and programming direction govern correctness; the documentation component flattens the bundle
5. [T04] Confer with systems analysts, engineers, programmers and others to design systems and to obtain information on project limitations and capabilities, performance requirements and interfaces. — joint system and interface design is skill-steep; the information-gathering component is flatter
6. [T01] Analyze information to determine, recommend, and plan installation of a new system or modification of an existing system. — system-change planning draws on design judgment but sits further from construction
7. [T08] Determine system performance standards. — setting standards needs technical insight, yet specifies targets rather than achieving them
8. [T12] Obtain and evaluate information on factors such as reporting formats required, costs, or security needs to determine hardware configuration. — configuration evaluation uses technical judgment, but on a hardware margin adjacent to software
9. [T14] Store, retrieve, and manipulate data for analysis of system capabilities and requirements. — data handling supports requirements analysis; skill matters moderately through its analytic use
10. [T05] Consult with customers or other departments on project status, proposals, or technical issues, such as software system design or maintenance. — technical advice benefits from expertise; status and proposal communication is flatter
11. [T15] Supervise and assign work to programmers, designers, technologists, technicians, or other engineering or scientific personnel. — decomposing and assigning work draws on design skill; supervision itself is more generic
12. [T16] Supervise the work of programmers, technologists and technicians and other engineering and scientific personnel. — oversight gains from technical review ability but rests mainly on general supervisory competence
13. [T03] Confer with data processing or project managers to obtain information on limitations or capabilities for data processing projects. — obtaining constraint information is preparatory input gathering with modest skill differentiation
14. [T06] Coordinate installation of software system. — installation coordination is downstream logistics, largely separable from design and development skill
15. [T11] Monitor functioning of equipment to ensure system operates in conformance with specifications. — conformance monitoring is routine observation; developer skill matters mainly once faults appear
16. [T13] Prepare reports or correspondence concerning project specifications, activities, or status. — reporting transmits work done elsewhere; quality varies little with development competence
17. [T17] Train users to use new or modified equipment. — user instruction is downstream of the software and weakly differentiated by development skill

### 5. Caveats

- [T09] is a bundled task. Developing validation procedures and directing programming are close to the core margin, while documentation is flatter. I place the whole task in the core set because the quality of the testing and programming components governs whether the completed work is correct, but the placement relative to [T02] and [T04] is uncertain.
- [T04] bundles system design with obtaining information. The design component governs the value of the task as described, since the conferring exists to produce a design; if the task is read mainly as information exchange it would fall toward [T03].
- [T02] versus [T10]: feasibility analysis and corrective modification are close. I rank [T10] higher because locating and repairing faults in existing code and improving performance is direct technical execution in which output differences between developers are especially pronounced, whereas feasibility judgments also depend on information outside the developer's competence.
- [T01], [T08], and [T12] are specification and planning tasks whose ordering among themselves is weakly identified. [T12] concerns hardware configuration, which is more central in systems-software settings than in application development; that is variation in emphasis, not a distinct sub-specialty, so I do not flag it.
- [T15] and [T16] are near-duplicates. [T15] is ranked slightly higher only because assigning work requires decomposing a system into pieces, which draws on design competence. Technical leadership can show a steeper gradient where supervision consists largely of design and code review; the task wording does not establish that, and the ordering against [T05] could plausibly reverse at high ability levels.
- [T11] and [T17] refer to equipment and are more typical of systems-oriented roles; their gradient is flat under the common competence comparison in either setting.
- The ranking is a qualitative, theory-based prior inferred from the task descriptions and the occupation description. Normalized ranks should not be read as measured productivity gradients.

### 6. Top and bottom checks

**Top 3.** [T07], [T10], and [T02] are where software design-and-development competence most directly determines output: creating the system, correcting and improving existing code, and judging whether a design can be built within constraints. In each, a more able developer produces proportionally much better results (sounder designs, faster and more complete fault correction, more accurate feasibility judgments) than a less able one given the same resources.

**Rank 1 versus rank 2.** [T07] is above [T10] because it covers original design and construction as well as modification, and it includes predicting the consequences of design choices, where the range of possible outcomes across ability levels is widest. [T10] operates within an existing design that constrains the solution space, so the proportional gain from greater skill is very large but somewhat narrower.

**Bottom 3.** [T11], [T13], and [T17] are monitoring, reporting, and user instruction. They sit downstream of the software itself, are comparatively easy to standardize or reassign to operations, administrative, or training staff, and their quality depends mainly on diligence and general communication ability rather than on development competence.

**Last versus second-to-last.** [T17] is below [T13] because project reports and correspondence about specifications still require an accurate understanding of the technical work to be stated correctly, whereas training users on new or modified equipment depends chiefly on instructional skill and familiarity with operating procedures, which developer competence improves least.

### 7. Near-miss explanation

[T15] Supervise and assign work to programmers, designers, technologists, technicians, or other engineering or scientific personnel looks senior and consequential, since it shapes the output of a whole team. It is not in the core set because, under the common competence comparison, greater software development skill raises supervisory performance less than it raises performance in design, construction, and debugging: much of what differentiates supervisors is general people-management and scheduling ability, which lies off the occupation's central comparative-advantage margin. Its authority and leverage do not themselves indicate a steeper occupation-specific gradient.

### 8. Machine-readable footer (required)

RANKING_JSON: ["T07", "T10", "T02", "T09", "T04", "T01", "T08", "T12", "T14", "T05", "T15", "T16", "T03", "T06", "T11", "T13", "T17"]
FLAGS_JSON: {"construct_strain": "LOW", "niche_tasks": []}
