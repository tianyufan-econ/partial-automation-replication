# Task-Level Automation Exposure Codebook

## Purpose
This codebook is designed for **task-level automation exposure (feasibility-based)**.

The object of classification is a **task as written**.  
The question is whether a technology family can perform a **substantial, operationally separable component** of that task.

This is not a measure of:
- realized adoption
- current deployment in the occupation
- generic usefulness
- productivity enhancement
- tool support without meaningful task substitution

## Design choices
This codebook uses:
1. **Tier 1:** technology class
2. **Tier 2:** technology family
3. **Mechanism mapping:** retained as ontology metadata for downstream analysis or second-pass coding
4. **Historical period metadata:** retained in the ontology only, not emitted in first-pass model output

## General coding rules

### 1. Unit of analysis
Code the **task statement itself**, not the occupation in general.

### 2. Positive coding rule
A technology family qualifies only if it can perform a **substantial, operationally separable component** of the task.

### 3. Exposure vs adoption
A task may be coded as exposed even if:
- adoption is rare
- adoption is recent
- adoption is establishment-specific
- labor displacement is incomplete

### 4. Assistance is not enough
Do not positively code a family merely because it can:
- assist the worker
- speed up the task
- provide information
- provide recommendations
- reduce burden
- autocomplete or draft fragments inside a larger human task

### 5. Bundled-task rule
If a task bundles automatable and non-automatable components, code the automatable component only and default to `MAJOR_COMPONENT`, not `FULL_TASK`.

### 6. System-of-record vs execution
Do not code transaction or workflow software just because a system stores or displays outputs.  
Code it only when the software performs a substantial part of the work itself.

### 7. Deterministic vs AI
- Use `SOFT` when execution is primarily rules-based, templated, structured, or deterministic.
- Use `AI` when execution depends on learned inference, semantic interpretation, prediction, adaptive optimization, or open-ended generation.

### 8. RPA residual rule
Use `SOFT_RPA_RESIDUAL` only when UI-level or cross-system scripted automation is the real substitution channel and no more specific native family fits better.

### 9. Traditional machine vision vs AI vision
- Use `EQUIP_AUTO_TEST` for deterministic inspection, fixed thresholds, conventional machine vision, and rule-based image inspection.
- Use `AI_PERCEPTION` only when recognition materially depends on learned pattern recognition.

### 10. Human approval does not negate exposure
A task can still be positively coded when a system performs the substantive component but a human routinely approves or monitors outputs.  
That difference should be reflected in autonomy metadata, not by forcing a negative code.

---

## First-pass field conventions

### `task_form`
- `SIMPLE`: one clear action and one clear object
- `COMPOUND`: multiple bundled sub-actions or separable components
- `VAGUE`: generic or underspecified wording

### `substitution_scope`
- `FULL_TASK`: the family can perform nearly the whole task as written
- `MAJOR_COMPONENT`: the family can perform a substantial separable component, but not nearly the whole task

### `ai_enabled`
- `YES`: learned inference materially drives the match
- `NO`: learned inference is not material

### `action_autonomy`
- `NA`: autonomy is not central because the family mainly records, captures, scores, or generates content
- `LOW`: continuous supervision or routine approval is required
- `MEDIUM`: routine cases can be handled autonomously with human-on-the-loop or exception review
- `HIGH`: the system acts autonomously in normal operations with limited human intervention

### `boundary_sensitivity`
- `LOW`: category boundary is clear
- `MEDIUM`: one meaningful nearby alternative exists
- `HIGH`: the task sits on a major ontology boundary and should receive extra audit attention

---

# Tier 1 classes

## `ROB`
**Label:** Robotics and embodied automation  
**Definition:** Reprogrammable robotic systems operating in physical space that directly perform movement, manipulation, or bounded service functions.

## `EQUIP`
**Label:** Dedicated equipment and process-control automation  
**Definition:** Non-robotic capital equipment or control systems that automatically execute predefined physical tasks, storage or retrieval steps, measurement routines, or control loops.

## `SOFT`
**Label:** Deterministic software automation  
**Definition:** Primarily rules-based software that automates transactions, routing, scheduling, structured capture, templated document production, modeling, or repetitive clerical and digital execution.

## `AI`
**Label:** Artificial-intelligence systems  
**Definition:** Inference-based systems that generate predictions, classifications, recommendations, control choices, dialogue, or content from data.

---

# Tier 2 families

## A. `ROB` Robotics and embodied automation

### `ROB_FIXED_MANIP`
- **Label:** Fixed or bounded robotic manipulation
- **Definition:** Reprogrammable robots performing repetitive handling, pick-and-place, welding, assembly, machine tending, palletizing, or similar manipulation in a fixed or bounded work area.
- **Code when:** The robot itself performs the manipulation in a structured station or bounded workspace.
- **Do not code when:** The system is dedicated non-robotic machinery, or mobility is central to the task.
- **Mechanism mapping:** `MECH_PHYS_MANIPULATION`, `MECH_PHYS_PROCESS_EXECUTION`
- **Historical metadata:** emergence `1960s`; diffusion `1980s-1990s`

### `ROB_AMR`
- **Label:** Autonomous mobile transport robots
- **Definition:** Mobile robots that autonomously navigate facilities to move materials, carts, or supplies without predefined guidepaths.
- **Code when:** The substantive automated component is autonomous transport or routing in a variable facility environment.
- **Do not code when:** The system follows fixed paths, wires, tape, or similar infrastructure. Use `EQUIP_AGV`.
- **Mechanism mapping:** `MECH_PHYS_MATERIAL_HANDLING`
- **Historical metadata:** emergence `2010s`; diffusion `2020s`

### `ROB_MOBILE_MANIP`
- **Label:** Mobile manipulation robots
- **Definition:** Robots that combine mobility with manipulation, such as autonomous picking, unloading, restocking, or mobile handling.
- **Code when:** Both movement and manipulation are essential to the automated component.
- **Do not code when:** The task is only transport or only fixed-station manipulation.
- **Mechanism mapping:** `MECH_PHYS_MATERIAL_HANDLING`, `MECH_PHYS_MANIPULATION`
- **Historical metadata:** emergence `2010s`; diffusion `2020s`

### `ROB_SERVICE_CLEAN_INSPECT`
- **Label:** Service robots for cleaning, inspection, patrol, or field surveying
- **Definition:** Robots performing bounded service tasks such as floor cleaning, pipe or facility inspection, patrol, or routine remote surveying.
- **Code when:** The robot itself executes a bounded service function in the environment.
- **Do not code when:** The task is mainly simple transport or fixed industrial manipulation.
- **Mechanism mapping:** `MECH_PHYS_PROCESS_EXECUTION`, `MECH_TEST_INSPECT`, `MECH_MONITOR_CONTROL`
- **Historical metadata:** emergence `1990s`; diffusion `2010s`

### `ROB_PROCEDURAL_SUPPORT`
- **Label:** Robotic procedural support
- **Definition:** Robotic systems executing bounded procedural or intervention steps under operator oversight, including surgical or similar procedural assistance.
- **Code when:** The robot performs precise, bounded procedural actions as part of the task.
- **Do not code when:** The system only provides visualization, records, or non-robotic instrumentation.
- **Mechanism mapping:** `MECH_PHYS_PROCESS_EXECUTION`, `MECH_PHYS_MANIPULATION`
- **Historical metadata:** emergence `1990s`; diffusion `2000s-2010s`

---

## B. `EQUIP` Dedicated equipment and process-control automation

### `EQUIP_FIXED_MACH`
- **Label:** Fixed dedicated machinery
- **Definition:** Dedicated non-robotic machinery executing stable fabrication or processing steps such as cutting, stamping, pressing, forming, filling, or sealing.
- **Code when:** The equipment directly performs the physical step.
- **Do not code when:** The system is a reprogrammable manipulator or only a powered hand tool.
- **Mechanism mapping:** `MECH_PHYS_PROCESS_EXECUTION`
- **Historical metadata:** emergence `PRE70`; diffusion `PRE70`

### `EQUIP_CNC`
- **Label:** CNC and CAM-linked execution
- **Definition:** Numerically controlled machining, routing, drilling, cutting, or toolpath execution systems.
- **Code when:** The task component is machining or toolpath execution rather than design work.
- **Do not code when:** The relevant automation is only drafting or design support.
- **Mechanism mapping:** `MECH_PHYS_PROCESS_EXECUTION`, `MECH_TEST_INSPECT`
- **Historical metadata:** emergence `1970s`; diffusion `1980s`

### `EQUIP_PROC_CTRL`
- **Label:** Process-control automation
- **Definition:** PLC, DCS, SCADA, and related automated control systems regulating production or service processes through feedback and actuation.
- **Code when:** The system senses, decides, and actuates automatically in a control loop.
- **Do not code when:** Sensors merely inform humans who still perform the actual control.
- **Mechanism mapping:** `MECH_MONITOR_CONTROL`
- **Historical metadata:** emergence `1970s`; diffusion `1980s`

### `EQUIP_PACK_LINE`
- **Label:** Packaging and bottling lines
- **Definition:** Automated filling, bottling, bagging, sealing, wrapping, labeling, and end-of-line packaging systems.
- **Code when:** The equipment itself performs the packaging or container-handling step.
- **Do not code when:** Workers still perform most of the packing and the equipment only assists.
- **Mechanism mapping:** `MECH_PHYS_PROCESS_EXECUTION`, `MECH_PHYS_MANIPULATION`
- **Historical metadata:** emergence `PRE70`; diffusion `PRE70`

### `EQUIP_CONVEY_SORT`
- **Label:** Conveyor and sortation systems
- **Definition:** Conveyorized transport, fixed sortation, diverters, and constrained material-flow systems in structured environments.
- **Code when:** The system physically moves, sorts, or routes items.
- **Do not code when:** Humans still perform the real routing logic and the system merely reduces carrying effort.
- **Mechanism mapping:** `MECH_PHYS_MATERIAL_HANDLING`
- **Historical metadata:** emergence `PRE70`; diffusion `PRE70`

### `EQUIP_ASRS`
- **Label:** Automated storage and retrieval systems
- **Definition:** Computer-controlled putaway and retrieval systems in defined storage locations.
- **Code when:** The substantive automated component is storage or retrieval itself.
- **Do not code when:** The real task is open-ended planning or supplier coordination.
- **Mechanism mapping:** `MECH_PHYS_MATERIAL_HANDLING`
- **Historical metadata:** emergence `1960s`; diffusion `1990s`

### `EQUIP_AGV`
- **Label:** Automated guided vehicles
- **Definition:** Guided internal transport vehicles following predefined routes, guidepaths, wires, tape, or similar infrastructure.
- **Code when:** The task component is repetitive internal transport on constrained paths.
- **Do not code when:** The vehicle navigates flexibly in variable environments. Use `ROB_AMR`.
- **Mechanism mapping:** `MECH_PHYS_MATERIAL_HANDLING`
- **Historical metadata:** emergence `PRE70`; diffusion `1980s-1990s`

### `EQUIP_AUTO_TEST`
- **Label:** Automated test, gauging, and deterministic inspection
- **Definition:** Automated test stands, gauges, probes, fixtures, and deterministic inspection systems, including rule-based machine vision.
- **Code when:** The equipment performs repeated standardized checking, measurement, or deterministic inspection.
- **Do not code when:** Recognition materially depends on learned pattern recognition. Use `AI_PERCEPTION`.
- **Mechanism mapping:** `MECH_TEST_INSPECT`
- **Historical metadata:** emergence `1960s`; diffusion `1980s-1990s`

### `EQUIP_LAB_AUTO`
- **Label:** Laboratory and sample-processing automation
- **Definition:** Analyzers, assay processors, auto-samplers, sample-preparation systems, and routine lab-throughput equipment.
- **Code when:** The automated component is assay execution, sample handling, or routine lab measurement.
- **Do not code when:** The core task is scientific interpretation or diagnosis itself.
- **Mechanism mapping:** `MECH_TEST_INSPECT`, `MECH_PHYS_PROCESS_EXECUTION`
- **Historical metadata:** emergence `1980s`; diffusion `1990s`

### `EQUIP_SENSOR_MON`
- **Label:** Threshold and telemetry monitoring equipment
- **Definition:** Sensor networks, telemetry, condition monitoring, and threshold-based alerting systems.
- **Code when:** The system takes over continuous watching, threshold detection, or alerting.
- **Do not code when:** The task depends on learned recognition or semantic interpretation. Use `AI_PERCEPTION`.
- **Mechanism mapping:** `MECH_MONITOR_CONTROL`
- **Historical metadata:** emergence `1970s-1980s`; diffusion `1990s`

### `EQUIP_BMS`
- **Label:** Building and facilities automation
- **Definition:** Building management and facilities-control systems for HVAC, lighting, access, and routine facility operations.
- **Code when:** The automated component is routine facilities monitoring or control.
- **Do not code when:** The relevant task is broader facilities management or exception-heavy diagnosis.
- **Mechanism mapping:** `MECH_MONITOR_CONTROL`
- **Historical metadata:** emergence `1970s`; diffusion `1990s-2000s`

### `EQUIP_SELF_SERVICE`
- **Label:** Physical self-service equipment
- **Definition:** Physical self-service hardware such as kiosks, self-checkout terminals, vending endpoints, or ATM-like machines when the hardware endpoint is the relevant automation.
- **Code when:** The physical machine itself is central to the routine transaction or service step.
- **Do not code when:** The task is mainly automated through the software transaction flow rather than the physical endpoint. Use `SOFT_SELF_SERVICE_TXN`.
- **Mechanism mapping:** `MECH_TXN_RECORD`, `MECH_DIALOGUE_FRONTEND`
- **Historical metadata:** emergence `1960s-1990s`; diffusion `1990s-2000s`

---

## C. `SOFT` Deterministic software automation

### `SOFT_TXN_RECORD`
- **Label:** Transaction, posting, and records software
- **Definition:** Rules-based software for payroll, billing, posting, reconciliation, claims processing, EDI exchange, and routine records handling.
- **Code when:** The software executes structured transaction processing or records work itself.
- **Do not code when:** The system only stores outcomes while humans do the substantive work.
- **Mechanism mapping:** `MECH_TXN_RECORD`
- **Historical metadata:** emergence `1960s-1970s`; diffusion `1980s-1990s`

### `SOFT_RULES_ROUTING`
- **Label:** Rules-based workflow, routing, assignment, and eligibility software
- **Definition:** Rules-based systems for workflow routing, task assignment, scheduling, queueing, explicit eligibility rules, and routine decision trees.
- **Code when:** The software routes, sequences, assigns, or screens routine cases using explicit rules.
- **Do not code when:** The task depends on learned inference or adaptive optimization. Use `AI_CLASSIFY_SCORE` or `AI_OPTIMIZE_CONTROL`.
- **Mechanism mapping:** `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `1990s`; diffusion `2000s`

### `SOFT_LOGISTICS_ADMIN`
- **Label:** Logistics, warehouse, and inventory administration software
- **Definition:** WMS, OMS, inventory, replenishment, shipment administration, and track-trace software for structured logistics work.
- **Code when:** The software executes the logistics administration, recording, or routing component itself.
- **Do not code when:** The automated component is physical movement or storage equipment.
- **Mechanism mapping:** `MECH_TXN_RECORD`, `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `1980s-1990s`; diffusion `1990s-2000s`

### `SOFT_STRUCTURED_CAPTURE`
- **Label:** Deterministic OCR and structured capture
- **Definition:** Deterministic OCR, e-forms, fixed-field extraction, and structured intake from relatively standardized documents.
- **Code when:** The automated component is transcription or field capture from standardized inputs.
- **Do not code when:** Semantic understanding of unstructured documents is required. Use `AI_DOC_AI`.
- **Mechanism mapping:** `MECH_CAPTURE_EXTRACT`
- **Historical metadata:** emergence `1960s-1980s`; diffusion `1980s-1990s`

### `SOFT_DOC_TEMPLATE`
- **Label:** Template-driven document assembly
- **Definition:** Deterministic assembly of standard documents from structured fields or predefined templates.
- **Code when:** The task is producing standard-form written artifacts from structured inputs.
- **Do not code when:** The content is open-ended generation, summarization, or rewriting. Use `AI_GEN_TEXT`.
- **Mechanism mapping:** `MECH_GENERATE_TEXT_CODE`
- **Historical metadata:** emergence `1980s`; diffusion `1990s-2000s`

### `SOFT_SELF_SERVICE_TXN`
- **Label:** Self-service transaction software
- **Definition:** Deterministic software that handles routine order entry, ticketing, payment, check-in, or cash-dispensing workflows.
- **Code when:** The transaction flow itself is the relevant automation.
- **Do not code when:** The physical self-service machine is the core technology. Use `EQUIP_SELF_SERVICE`.
- **Mechanism mapping:** `MECH_TXN_RECORD`, `MECH_DIALOGUE_FRONTEND`
- **Historical metadata:** emergence `1960s-1990s`; diffusion `1990s-2000s`

### `SOFT_IVR_ROUTE`
- **Label:** IVR and scripted telecom routing
- **Definition:** Auto-attendants, phone trees, scripted call routing, and deterministic telecom triage.
- **Code when:** The automated component is routine call answering, menu routing, or distribution.
- **Do not code when:** The system conducts flexible language interaction. Use `AI_AGENTIC_DIALOGUE`.
- **Mechanism mapping:** `MECH_DIALOGUE_FRONTEND`, `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `1970s`; diffusion `1980s-1990s`

### `SOFT_CAD_SIM`
- **Label:** Deterministic CAD, BIM, CAE, CAM, and simulation software
- **Definition:** Structured design, drafting, modeling, CAM linkage, or simulation software that automates formal drawing, modeling, or standard simulation from explicit inputs and rules.
- **Code when:** The software automates a structured drafting, modeling, or standard simulation component.
- **Do not code when:** The output depends on learned inference, generative design, or AI-assisted optimization. Use `AI_OPTIMIZE_CONTROL`, `AI_GEN_TEXT`, `AI_CODE_GEN`, or `AI_GEN_MULTIMODAL` as appropriate.
- **Mechanism mapping:** `MECH_MODEL_SIMULATE`
- **Historical metadata:** emergence `1970s-1980s`; diffusion `1980s-1990s`

### `SOFT_ESTIMATING_CONFIG`
- **Label:** Structured estimating, parts configuration, and work-planning software
- **Definition:** Rules-based software that generates parts lists, cost estimates, labor estimates, standard scopes, quotes, budgets, or standard work procedures from structured job parameters, catalogs, diagrams, or manuals.
- **Code when:** The task centers on producing structured estimates, quotes, parts lists, or standard work procedures from catalog/manual/parameter inputs.
- **Do not code when:** The estimation requires open-ended judgment, learned prediction, or context-rich inference. Use `AI_FORECAST` or `AI_GEN_TEXT`.
- **Mechanism mapping:** `MECH_TXN_RECORD`, `MECH_MODEL_SIMULATE`
- **Historical metadata:** emergence `1980s-1990s`; diffusion `1990s-2000s`

### `SOFT_RPA_RESIDUAL`
- **Label:** Residual RPA and UI-script automation
- **Definition:** UI-level, cross-system, or script-based repetitive automation where no more specific native software family better captures the task.
- **Code when:** The real substitution channel is residual scripted UI/API automation across systems.
- **Do not code when:** A more specific native software family captures the task more directly.
- **Mechanism mapping:** `MECH_TXN_RECORD`, `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `1990s-2000s`; diffusion `2010s`

---

## D. `AI` Artificial-intelligence systems

### `AI_PERCEPTION`
- **Label:** Non-document perception AI
- **Definition:** AI for image recognition, computer vision, speech recognition, audio processing, or general learned perception outside document-understanding tasks.
- **Code when:** The automated component is learned recognition or classification of non-document perceptual input.
- **Do not code when:** The task is document understanding. Use `AI_DOC_AI`.
- **Mechanism mapping:** `MECH_TEST_INSPECT`, `MECH_CLASSIFY_SCORE`
- **Historical metadata:** emergence `1990s`; diffusion `2010s`

### `AI_DOC_AI`
- **Label:** Intelligent document understanding
- **Definition:** AI systems that semantically interpret semi-structured or unstructured documents, extract fields, classify documents, or interpret document content.
- **Code when:** The automated component requires true document understanding, not just fixed-field extraction.
- **Do not code when:** Deterministic OCR on standardized forms is enough. Use `SOFT_STRUCTURED_CAPTURE`.
- **Mechanism mapping:** `MECH_CAPTURE_EXTRACT`, `MECH_CLASSIFY_SCORE`
- **Historical metadata:** emergence `2010s`; diffusion `2020s`

### `AI_CLASSIFY_SCORE`
- **Label:** AI classification, scoring, ranking, and anomaly detection
- **Definition:** AI systems that score, rank, classify, detect fraud, flag anomalies, or estimate case-level probabilities.
- **Code when:** The automated component is learned scoring, classification, ranking, or anomaly detection.
- **Do not code when:** The task is handled by explicit deterministic thresholds or rules trees. Use `SOFT_RULES_ROUTING`.
- **Mechanism mapping:** `MECH_CLASSIFY_SCORE`
- **Historical metadata:** emergence `1990s-2000s`; diffusion `2010s`

### `AI_FORECAST`
- **Label:** AI forecasting and predictive estimation
- **Definition:** AI systems that forecast demand, failure, throughput, risk trajectories, or other future quantities.
- **Code when:** The automated component is forecasting or predictive estimation over time or state evolution.
- **Do not code when:** The task is a deterministic business rule or one-shot case scoring better captured by `AI_CLASSIFY_SCORE`.
- **Mechanism mapping:** `MECH_FORECAST`
- **Historical metadata:** emergence `1990s-2000s`; diffusion `2010s`

### `AI_OPTIMIZE_CONTROL`
- **Label:** AI optimization and adaptive control
- **Definition:** AI systems for dynamic routing, allocation, scheduling, adaptive process settings, reinforcement-style control, or optimization under changing conditions.
- **Code when:** The automated component is choosing among alternatives or controlling a process using learned or adaptive inference.
- **Do not code when:** Routing or assignment is fixed by explicit deterministic rules. Use `SOFT_RULES_ROUTING` or `EQUIP_PROC_CTRL`.
- **Mechanism mapping:** `MECH_MONITOR_CONTROL`, `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `1990s-2000s`; diffusion `2010s`

### `AI_GEN_TEXT`
- **Label:** Generative text AI
- **Definition:** AI systems generating, rewriting, summarizing, translating, or drafting text.
- **Code when:** The automated component is generating a substantial first-pass written artifact or semantic rewrite.
- **Do not code when:** The task is only deterministic template filling. Use `SOFT_DOC_TEMPLATE`.
- **Mechanism mapping:** `MECH_GENERATE_TEXT_CODE`
- **Historical metadata:** emergence `2020s`; diffusion `2020s`

### `AI_CODE_GEN`
- **Label:** Code-generation AI
- **Definition:** AI systems generating, completing, or transforming executable code, queries, scripts, or programming artifacts.
- **Code when:** The automated component is substantive code or script generation.
- **Do not code when:** The task is ordinary deterministic software execution or template assembly.
- **Mechanism mapping:** `MECH_GENERATE_TEXT_CODE`
- **Historical metadata:** emergence `2020s`; diffusion `2020s`

### `AI_GEN_MULTIMODAL`
- **Label:** Multimodal generative AI
- **Definition:** AI systems generating or transforming images, audio, video, or multimodal content.
- **Code when:** The automated component is generating or transforming non-text content.
- **Do not code when:** The system is performing recognition without generation.
- **Mechanism mapping:** `MECH_GENERATE_MULTIMODAL`
- **Historical metadata:** emergence `2020s`; diffusion `2020s`

### `AI_AGENTIC_DIALOGUE`
- **Label:** Conversational and agentic AI
- **Definition:** AI systems conducting flexible routine dialogue, triage, information retrieval, or front-end service interactions, including agentic assistants.
- **Code when:** The automated component is interactive routine dialogue or conversational front-end handling.
- **Do not code when:** The interaction is a scripted phone tree or deterministic menu. Use `SOFT_IVR_ROUTE`.
- **Mechanism mapping:** `MECH_DIALOGUE_FRONTEND`, `MECH_ROUTE_ASSIGN`
- **Historical metadata:** emergence `2010s`; diffusion `2020s`

---

# Mechanism mapping glossary
These mechanisms are ontology metadata for downstream use or second-pass coding.
They are not required in the first-pass classifier output.

- `MECH_PHYS_PROCESS_EXECUTION` — execute a physical production or service step
- `MECH_PHYS_MANIPULATION` — grasp, place, weld, assemble, palletize, or otherwise manipulate objects
- `MECH_PHYS_MATERIAL_HANDLING` — move, sort, route, retrieve, or store physical items
- `MECH_MONITOR_CONTROL` — monitor state, optimize settings, or actuate in a control loop
- `MECH_TEST_INSPECT` — test, gauge, inspect, or measure under standardized conditions
- `MECH_TXN_RECORD` — post, reconcile, clear, record, or process routine transactions and records
- `MECH_ROUTE_ASSIGN` — route, assign, queue, dispatch, or sequence work or cases
- `MECH_CAPTURE_EXTRACT` — transcribe, capture fields, parse, or extract structured information
- `MECH_MODEL_SIMULATE` — generate structured models, drawings, CAM paths, or simulation outputs
- `MECH_CLASSIFY_SCORE` — classify, score, rank, or detect anomalies
- `MECH_FORECAST` — forecast future quantities, failures, or outcomes
- `MECH_GENERATE_TEXT_CODE` — generate or rewrite text or code
- `MECH_GENERATE_MULTIMODAL` — generate or transform image, audio, video, or multimodal content
- `MECH_DIALOGUE_FRONTEND` — conduct routine dialogue, triage, or front-end interaction

---

# Recommended first-pass output fields
The first-pass classifier should output:

- `task_id`
- `task_text`
- `task_form`
- `core_action_summary`
- `overall_exposure`
- `technology_matches`
  - `tier1_class`
  - `tier2_family`
  - `automated_component_text` — short phrase naming the automated component
  - `substitution_scope`
  - `ai_enabled`
  - `rationale_short`
- `noncoding_reason`
- `notes`

Historical periods and mechanism mappings should be joined downstream from this codebook.