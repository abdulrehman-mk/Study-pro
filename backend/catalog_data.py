"""
Curated programs, courses and topics behind the suggestions.

Plain text so it is easy to extend: add a line, nothing else changes.

PROGRAMS: "## Group" starts a group of programs; each program line is
    Program name: CODE Course name; CODE Course name; ...
COURSES: one course per line,
    Course name | topic; topic; topic
Every course named under a program must have a line in COURSES (a test
checks this).
"""

PROGRAMS = """
## Computing
BS Computer Science: CS101 Programming Fundamentals; CS102 Object-Oriented Programming; CS201 Data Structures & Algorithms; CS202 Digital Logic Design; CS203 Discrete Structures; CS204 Computer Organization & Assembly Language; CS301 Database Systems; CS302 Computer Networks; CS303 Theory of Automata; CS304 Operating Systems; CS305 Design & Analysis of Algorithms; CS306 Software Engineering; CS307 Web Engineering; CS401 Artificial Intelligence; CS402 Compiler Construction; CS403 Human-Computer Interaction; CS404 Parallel & Distributed Computing; CS405 Information Security
BS Software Engineering: CS101 Programming Fundamentals; CS102 Object-Oriented Programming; CS201 Data Structures & Algorithms; CS301 Database Systems; SE201 Software Engineering; SE202 Software Requirements Engineering; SE301 Software Design & Architecture; SE302 Software Construction & Development; SE303 Software Quality Engineering; SE304 Software Project Management; SE305 Web Engineering; SE306 Mobile Application Development; SE401 Formal Methods in Software Engineering; SE402 Software Re-Engineering; CS302 Computer Networks; CS304 Operating Systems; SE403 Human-Computer Interaction
BS Artificial Intelligence: CS101 Programming Fundamentals; CS102 Object-Oriented Programming; CS201 Data Structures & Algorithms; MT201 Linear Algebra; MT202 Probability & Statistics; AI201 Artificial Intelligence; AI202 Machine Learning; AI301 Deep Learning; AI302 Natural Language Processing; AI303 Computer Vision; AI304 Knowledge Representation & Reasoning; AI401 Reinforcement Learning; AI402 Robotics; CS301 Database Systems; CS304 Operating Systems
BS Data Science: CS101 Programming Fundamentals; CS201 Data Structures & Algorithms; MT201 Linear Algebra; MT202 Probability & Statistics; DS201 Introduction to Data Science; DS202 Data Wrangling & Visualization; DS301 Data Mining; DS302 Machine Learning; DS303 Big Data Analytics; DS304 Data Warehousing & Business Intelligence; DS401 Deep Learning; DS402 Natural Language Processing; CS301 Database Systems; DS403 Cloud Computing
BS Cyber Security: CS101 Programming Fundamentals; CS102 Object-Oriented Programming; CS201 Data Structures & Algorithms; CS302 Computer Networks; CS304 Operating Systems; CY201 Information Security; CY202 Cryptography; CY301 Network Security; CY302 Ethical Hacking & Penetration Testing; CY303 Digital Forensics; CY304 Secure Software Development; CY401 Malware Analysis; CY402 Cyber Law & Ethics; CY403 Security Operations & Incident Response
BS Information Technology: CS101 Programming Fundamentals; CS102 Object-Oriented Programming; CS201 Data Structures & Algorithms; CS301 Database Systems; CS302 Computer Networks; CS304 Operating Systems; IT201 Web Technologies; IT202 System Administration; IT301 Cloud Computing; IT302 Information Security; IT303 IT Project Management; IT304 Mobile Application Development; IT401 Enterprise Systems; IT402 E-Commerce
BS Computer Engineering: CS101 Programming Fundamentals; CE101 Circuit Analysis; CE201 Digital Logic Design; CE202 Electronic Devices & Circuits; CE203 Signals & Systems; CE204 Computer Organization & Assembly Language; CE301 Microprocessors & Microcontrollers; CE302 Computer Architecture; CE303 Embedded Systems; CE304 Computer Networks; CE305 Operating Systems; CE401 VLSI Design; CE402 Digital Signal Processing; CS201 Data Structures & Algorithms

## Engineering and architecture
BE Electrical Engineering: EE101 Circuit Analysis; EE102 Programming Fundamentals; EE201 Electronic Devices & Circuits; EE202 Digital Logic Design; EE203 Signals & Systems; EE204 Electrical Machines; EE205 Electromagnetic Field Theory; EE301 Control Systems; EE302 Power Systems Analysis; EE303 Power Electronics; EE304 Communication Systems; EE305 Microprocessors & Microcontrollers; EE401 Digital Signal Processing; EE402 Power Distribution & Utilization; MT201 Linear Algebra; MT203 Differential Equations
BE Mechanical Engineering: ME101 Engineering Drawing; ME102 Engineering Statics; ME201 Engineering Dynamics; ME202 Mechanics of Materials; ME203 Thermodynamics; ME204 Fluid Mechanics; ME301 Heat & Mass Transfer; ME302 Machine Design; ME303 Manufacturing Processes; ME304 Mechanics of Machines; ME305 Refrigeration & Air Conditioning; ME401 Internal Combustion Engines; ME402 Control Systems; MT203 Differential Equations
BE Civil Engineering: CV101 Engineering Drawing; CV102 Engineering Statics; CV201 Mechanics of Materials; CV202 Surveying; CV203 Fluid Mechanics; CV204 Engineering Geology; CV301 Structural Analysis; CV302 Reinforced Concrete Design; CV303 Soil Mechanics; CV304 Transportation Engineering; CV305 Hydrology & Water Resources; CV401 Steel Structures; CV402 Construction Management; CV403 Environmental Engineering
BE Chemical Engineering: CH101 Chemical Process Principles; CH201 Thermodynamics; CH202 Fluid Mechanics; CH203 Organic Chemistry; CH301 Heat & Mass Transfer; CH302 Chemical Reaction Engineering; CH303 Mass Transfer Operations; CH304 Process Control; CH401 Plant Design & Economics; CH402 Petroleum Refining; MT203 Differential Equations
Bachelor of Architecture: AR101 Architectural Design Studio; AR102 Architectural Drawing & Graphics; AR201 History of Architecture; AR202 Building Construction; AR203 Building Materials; AR301 Structures for Architects; AR302 Environmental Design & Building Services; AR303 Urban Design & Planning; AR401 Professional Practice & Building Codes; AR402 Computer-Aided Design (CAD & BIM)

## Business and commerce
BBA: BA101 Principles of Management; BA102 Financial Accounting; BA103 Business Mathematics; BA104 Business Communication; BA201 Principles of Marketing; BA202 Microeconomics; BA203 Macroeconomics; BA204 Business Statistics; BA205 Organizational Behavior; BA301 Human Resource Management; BA302 Financial Management; BA303 Cost & Management Accounting; BA304 Operations Management; BA305 Business Law; BA401 Strategic Management; BA402 Entrepreneurship; BA403 Business Research Methods
BS Accounting and Finance: AF101 Financial Accounting; AF102 Business Mathematics; AF201 Cost & Management Accounting; AF202 Corporate Finance; AF203 Intermediate Financial Accounting; AF204 Business Statistics; AF301 Auditing; AF302 Taxation; AF303 Financial Statement Analysis; AF304 Investment Analysis & Portfolio Management; AF401 Islamic Banking & Finance; AF402 Financial Markets & Institutions; AF403 Business Law
BS Economics: EC101 Microeconomics; EC102 Macroeconomics; EC103 Business Mathematics; EC201 Intermediate Microeconomics; EC202 Intermediate Macroeconomics; EC203 Business Statistics; EC204 Mathematical Economics; EC301 Econometrics; EC302 Development Economics; EC303 International Economics; EC304 Monetary Economics; EC305 Public Finance; EC401 Pakistan Economy
BS Commerce: CM101 Financial Accounting; CM102 Business Mathematics; CM103 Principles of Commerce; CM201 Cost & Management Accounting; CM202 Microeconomics; CM203 Business Statistics; CM204 Business Communication; CM301 Auditing; CM302 Taxation; CM303 Banking Law & Practice; CM304 Business Law; CM401 Financial Management

## Sciences and mathematics
BS Mathematics: MT101 Calculus I; MT102 Calculus II; MT201 Linear Algebra; MT203 Differential Equations; MT202 Probability & Statistics; MT204 Discrete Mathematics; MT301 Real Analysis; MT302 Abstract Algebra; MT303 Complex Analysis; MT304 Numerical Analysis; MT305 Topology; MT401 Partial Differential Equations; MT402 Mathematical Methods
BS Physics: PH101 Mechanics; PH102 Electricity & Magnetism; PH103 Calculus I; PH201 Waves & Oscillations; PH202 Thermal & Statistical Physics; PH203 Mathematical Methods; PH204 Modern Physics; PH301 Quantum Mechanics; PH302 Classical Mechanics; PH303 Electromagnetic Theory; PH304 Solid State Physics; PH401 Nuclear Physics; PH402 Electronics
BS Chemistry: CHM101 General Chemistry; CHM201 Organic Chemistry; CHM202 Inorganic Chemistry; CHM203 Physical Chemistry; CHM204 Analytical Chemistry; CHM301 Biochemistry; CHM302 Spectroscopy; CHM303 Polymer Chemistry; CHM304 Environmental Chemistry; CHM401 Industrial Chemistry
BS Biotechnology: BT101 Cell Biology; BT102 General Chemistry; BT201 Biochemistry; BT202 Genetics; BT203 Microbiology; BT204 Molecular Biology; BT301 Genetic Engineering; BT302 Immunology; BT303 Bioinformatics; BT304 Fermentation Technology; BT401 Plant Biotechnology; BT402 Biostatistics

## Health sciences
MBBS: MB101 Gross Anatomy; MB102 Physiology; MB103 Biochemistry; MB201 Pathology; MB202 Pharmacology; MB203 Microbiology; MB204 Community Medicine; MB205 Forensic Medicine; MB301 Medicine; MB302 Surgery; MB303 Obstetrics & Gynaecology; MB304 Paediatrics; MB305 Ophthalmology; MB306 ENT
Doctor of Pharmacy (Pharm-D): PD101 Pharmaceutical Chemistry; PD102 Physiology; PD103 Biochemistry; PD201 Pharmaceutics; PD202 Pharmacology; PD203 Pharmacognosy; PD204 Microbiology; PD301 Pharmaceutical Analysis; PD302 Clinical Pharmacy; PD303 Pathology; PD401 Hospital Pharmacy; PD402 Pharmacy Law & Ethics
BS Nursing: NR101 Gross Anatomy; NR102 Physiology; NR103 Fundamentals of Nursing; NR201 Adult Health Nursing; NR202 Pharmacology; NR203 Microbiology; NR204 Pathology; NR301 Paediatric Nursing; NR302 Mental Health Nursing; NR303 Community Health Nursing; NR401 Midwifery; NR402 Nursing Leadership & Management
Doctor of Physical Therapy (DPT): PT101 Gross Anatomy; PT102 Physiology; PT103 Biochemistry; PT201 Kinesiology; PT202 Biomechanics; PT203 Pathology; PT204 Pharmacology; PT301 Exercise Physiology; PT302 Musculoskeletal Physical Therapy; PT303 Neurological Physical Therapy; PT401 Cardiopulmonary Physical Therapy; PT402 Electrotherapy

## Social sciences, arts and law
BS Psychology: PS101 Introduction to Psychology; PS201 Developmental Psychology; PS202 Social Psychology; PS203 Cognitive Psychology; PS204 Biological Psychology; PS205 Research Methods in Psychology; PS206 Probability & Statistics; PS301 Abnormal Psychology; PS302 Psychological Assessment; PS303 Personality Psychology; PS304 Counseling Psychology; PS401 Clinical Psychology; PS402 Organizational Psychology
BS English: EN101 Introduction to Literature; EN102 Introduction to Linguistics; EN201 Phonetics & Phonology; EN202 Morphology & Syntax; EN203 Poetry; EN204 Drama; EN205 Novel; EN301 Literary Criticism & Theory; EN302 Sociolinguistics; EN303 Discourse Analysis; EN304 Pakistani Literature in English; EN401 English Language Teaching
BS Media and Communication: MC101 Introduction to Mass Communication; MC102 Communication Theories; MC201 News Reporting & Writing; MC202 Editing & Design; MC203 Broadcast Journalism; MC204 Advertising; MC205 Public Relations; MC301 Media Laws & Ethics; MC302 Digital & Social Media; MC303 Documentary & Film Production; MC401 Media Research Methods
BS International Relations: IR101 Introduction to International Relations; IR102 Introduction to Political Science; IR201 Theories of International Relations; IR202 Foreign Policy of Pakistan; IR203 International Organizations; IR204 International Law; IR301 Diplomacy; IR302 Global Political Economy; IR303 Conflict Resolution & Peace Studies; IR304 Strategic & Security Studies; IR401 Regional Politics of South Asia
LLB: LW101 Legal System of Pakistan; LW102 Law of Contract; LW103 Law of Torts; LW201 Constitutional Law of Pakistan; LW202 Criminal Law; LW203 Islamic Jurisprudence; LW204 Law of Property; LW301 Civil Procedure Code; LW302 Criminal Procedure Code; LW303 Law of Evidence; LW304 Company Law; LW401 Labour & Employment Law; LW402 Legal Drafting & Pleadings
"""

COURSES = """
Programming Fundamentals | Variables, Data Types & Operators; Conditionals & Loops; Functions & Recursion; Arrays & Strings; Pointers & Dynamic Memory; Structures; File Handling; Debugging & Problem Solving
Object-Oriented Programming | Classes, Objects & Constructors; Encapsulation & Access Modifiers; Inheritance; Polymorphism & Virtual Functions; Abstract Classes & Interfaces; Operator Overloading; Exception Handling; Templates & Generics
Data Structures & Algorithms | Arrays & Linked Lists; Stacks & Queues; Recursion; Binary Trees & Binary Search Trees; AVL Trees & Balancing; Heaps & Priority Queues; Hashing & Hash Tables; Graphs: BFS & DFS; Sorting Algorithms (Merge, Quick, Heap); Searching & Complexity (Big-O)
Digital Logic Design | Number Systems & Codes; Boolean Algebra & Logic Gates; Karnaugh Maps & Minimization; Combinational Circuits (Adders, Multiplexers, Decoders); Flip-Flops & Latches; Registers & Counters; Sequential Circuit Design & State Machines; Memory & Programmable Logic
Discrete Structures | Propositional Logic & Truth Tables; Predicates & Quantifiers; Proof Techniques & Induction; Sets, Relations & Functions; Counting, Permutations & Combinations; Recurrence Relations; Graphs & Trees; Boolean Algebra
Discrete Mathematics | Propositional & Predicate Logic; Proof Techniques & Induction; Sets, Relations & Functions; Counting & Pigeonhole Principle; Recurrence Relations; Graph Theory; Trees; Number Theory & Modular Arithmetic
Computer Organization & Assembly Language | Data Representation; CPU Registers & Instruction Cycle; Addressing Modes; Assembly Instructions (MOV, Arithmetic, Logic); Loops & Conditional Jumps; Procedures & the Stack; Interrupts; Memory Organization
Database Systems | ER Modeling; Relational Model & Keys; Relational Algebra; SQL: DDL, DML & Joins; Subqueries, Views & Aggregation; Normalization (1NF to BCNF); Indexing & B+ Trees; Transactions & ACID Properties; Concurrency Control & Recovery
Computer Networks | OSI & TCP/IP Models; Physical Layer & Transmission Media; Data Link Layer: Framing & Error Detection; MAC Protocols & Ethernet; IP Addressing & Subnetting; Routing Algorithms (Distance Vector, Link State); TCP, UDP & Congestion Control; Application Layer: HTTP, DNS, DHCP, Email
Theory of Automata | Alphabets, Strings & Languages; Regular Expressions; Finite Automata (DFA & NFA); NFA to DFA Conversion; Regular Grammars & Pumping Lemma; Context-Free Grammars & Parse Trees; Pushdown Automata; Turing Machines & Decidability
Operating Systems | Processes & Threads; CPU Scheduling (FCFS, SJF, Round Robin, Priority); Process Synchronization & Semaphores; Classic Synchronization Problems; Deadlocks & Banker's Algorithm; Memory Management & Paging; Virtual Memory & Page Replacement; File Systems & Disk Scheduling
Design & Analysis of Algorithms | Asymptotic Analysis; Divide & Conquer; Recurrences & Master Theorem; Greedy Algorithms; Dynamic Programming; Graph Algorithms: Shortest Paths; Minimum Spanning Trees; NP-Completeness
Software Engineering | Software Process Models (Waterfall, Spiral, Agile); Scrum & Agile Practices; Requirements Engineering; Use Cases & UML Diagrams; Software Design Principles; Design Patterns; Software Testing; Software Maintenance & Evolution
Web Engineering | HTML & Semantic Markup; CSS & Responsive Design; JavaScript & the DOM; Client-Server Model & HTTP; Front-End Frameworks (React); Back-End APIs & REST; Databases for Web Apps; Web Security (XSS, CSRF, SQL Injection)
Artificial Intelligence | Intelligent Agents; Uninformed Search (BFS, DFS, UCS); Informed Search (A*, Heuristics); Adversarial Search: Minimax & Alpha-Beta; Constraint Satisfaction Problems; Propositional & First-Order Logic; Probabilistic Reasoning & Bayesian Networks; Introduction to Machine Learning
Compiler Construction | Phases of a Compiler; Lexical Analysis & Tokens; Syntax Analysis: Top-Down Parsing; Bottom-Up Parsing (LR, SLR, LALR); Syntax-Directed Translation; Semantic Analysis & Symbol Tables; Intermediate Code Generation; Code Optimization & Generation
Human-Computer Interaction | Human Factors & Cognition; Usability Principles & Heuristics; User-Centered Design Process; Requirements & User Research; Prototyping & Wireframes; Interaction Design Patterns; Usability Evaluation & Testing; Accessibility
Parallel & Distributed Computing | Parallel Architectures & Flynn's Taxonomy; Shared vs Distributed Memory; Threads & OpenMP; Message Passing with MPI; Speedup, Efficiency & Amdahl's Law; Synchronization & Load Balancing; Distributed Systems Concepts; GPU Computing Basics
Information Security | CIA Triad & Security Principles; Threats, Vulnerabilities & Attacks; Symmetric & Asymmetric Encryption; Hashing & Digital Signatures; Authentication & Access Control; Network Security Basics; Malware Types; Security Policies & Risk Management
Software Requirements Engineering | Requirements Engineering Process; Elicitation Techniques; Functional vs Non-Functional Requirements; Use Case Modeling; Requirements Specification (SRS); Requirements Validation; Requirements Management & Traceability; Prototyping
Software Design & Architecture | Design Principles (SOLID); Architectural Styles (Layered, Client-Server, MVC); Microservices; Creational Design Patterns; Structural Design Patterns; Behavioral Design Patterns; UML Class & Sequence Diagrams; Architecture Evaluation
Software Construction & Development | Coding Standards & Clean Code; Version Control with Git; Refactoring; Defensive Programming & Error Handling; Unit Testing & TDD; Build Tools & Continuous Integration; Code Reviews; Debugging Techniques
Software Quality Engineering | Software Quality Models; Verification & Validation; Black-Box Testing Techniques; White-Box Testing & Coverage; Integration & System Testing; Test Planning & Test Cases; Defect Management; Software Metrics
Software Project Management | Project Life Cycle; Estimation (COCOMO, Function Points); Scheduling: Gantt Charts & CPM; Risk Management; Team Management; Configuration Management; Agile Project Management; Project Monitoring & Control
Mobile Application Development | Mobile Platforms (Android, iOS); App Lifecycle & Activities; UI Layouts & Navigation; Data Storage & SQLite; Networking & APIs; Permissions & Security; Cross-Platform Development (Flutter, React Native); Publishing Apps
Formal Methods in Software Engineering | Introduction to Formal Methods; Set Theory & Logic for Specification; Z Notation; State-Based Specification; Pre- and Postconditions; Model Checking; Formal Verification; Refinement
Software Re-Engineering | Legacy Systems; Reverse Engineering; Code Restructuring & Refactoring; Data Re-Engineering; Program Comprehension; Migration Strategies; Software Maintenance Models; Re-Engineering Tools
Linear Algebra | Systems of Linear Equations; Gaussian Elimination; Matrices & Matrix Operations; Determinants; Vector Spaces & Subspaces; Linear Independence, Basis & Dimension; Linear Transformations; Eigenvalues & Eigenvectors; Orthogonality & Least Squares
Probability & Statistics | Descriptive Statistics; Probability Rules & Bayes' Theorem; Random Variables; Binomial & Poisson Distributions; Normal Distribution; Sampling Distributions; Confidence Intervals; Hypothesis Testing; Correlation & Regression
Machine Learning | Supervised vs Unsupervised Learning; Linear Regression; Logistic Regression; Decision Trees & Random Forests; Support Vector Machines; K-Nearest Neighbors; Clustering: K-Means; Model Evaluation & Cross-Validation; Overfitting & Regularization
Deep Learning | Neural Networks & Perceptron; Backpropagation & Gradient Descent; Activation & Loss Functions; Convolutional Neural Networks; Recurrent Neural Networks & LSTM; Regularization: Dropout & Batch Norm; Transfer Learning; Transformers & Attention
Natural Language Processing | Text Preprocessing & Tokenization; N-gram Language Models; Part-of-Speech Tagging; Word Embeddings (Word2Vec, GloVe); Text Classification & Sentiment Analysis; Named Entity Recognition; Sequence Models; Transformers & Large Language Models
Computer Vision | Image Formation & Representation; Image Filtering & Convolution; Edge & Corner Detection; Feature Descriptors (SIFT, ORB); Image Segmentation; Object Detection; CNNs for Vision; Camera Geometry & Stereo
Knowledge Representation & Reasoning | Propositional Logic; First-Order Logic; Inference & Resolution; Semantic Networks & Frames; Ontologies; Rule-Based Systems; Reasoning Under Uncertainty; Description Logics
Reinforcement Learning | Markov Decision Processes; Bellman Equations; Dynamic Programming: Policy & Value Iteration; Monte Carlo Methods; Temporal-Difference Learning; Q-Learning & SARSA; Deep Q-Networks; Policy Gradient Methods
Robotics | Robot Components & Sensors; Kinematics; Inverse Kinematics; Robot Dynamics; Motion Planning; Localization & Mapping (SLAM); Control of Robots; Robot Perception
Introduction to Data Science | Data Science Life Cycle; Python for Data Science; Data Collection & Sources; Exploratory Data Analysis; Data Cleaning; Feature Engineering; Basic Predictive Modeling; Ethics & Privacy in Data
Data Wrangling & Visualization | Data Cleaning & Missing Values; Pandas DataFrames; Merging, Grouping & Reshaping; Visualization Principles; Charts with Matplotlib & Seaborn; Interactive Dashboards; Storytelling with Data; Visualizing Distributions & Relationships
Data Mining | Data Preprocessing; Association Rule Mining (Apriori); Classification Techniques; Clustering Techniques; Outlier Detection; Evaluation of Mining Results; Text Mining; Data Mining Applications
Big Data Analytics | Characteristics of Big Data (5 Vs); Hadoop & HDFS; MapReduce; Apache Spark; NoSQL Databases; Stream Processing; Data Lakes; Scalable Machine Learning
Data Warehousing & Business Intelligence | Data Warehouse Architecture; Dimensional Modeling: Star & Snowflake Schemas; ETL Process; OLAP Operations; Data Marts; BI Reporting & Dashboards; Data Quality; KPIs & Analytics
Cloud Computing | Cloud Service Models (IaaS, PaaS, SaaS); Deployment Models; Virtualization; Containers & Docker; Cloud Storage; Scalability & Load Balancing; Cloud Security; Serverless Computing
Cryptography | Classical Ciphers; Symmetric Ciphers (DES, AES); Block Cipher Modes; Public-Key Cryptography (RSA); Diffie-Hellman Key Exchange; Hash Functions & MACs; Digital Signatures & Certificates; Elliptic Curve Cryptography
Network Security | Network Threats & Attacks; Firewalls; Intrusion Detection & Prevention; VPNs & IPsec; TLS/SSL; Wireless Security; Network Access Control; Security Monitoring
Ethical Hacking & Penetration Testing | Penetration Testing Methodology; Reconnaissance & Footprinting; Scanning & Enumeration; Vulnerability Assessment; System Exploitation; Web Application Attacks; Password Attacks; Reporting Findings
Digital Forensics | Forensic Process & Chain of Custody; Evidence Acquisition; File System Forensics; Memory Forensics; Network Forensics; Mobile Device Forensics; Forensic Tools; Legal Aspects & Reporting
Secure Software Development | Secure SDLC; Threat Modeling; OWASP Top 10; Input Validation; Authentication & Session Security; Secure Coding Practices; Security Testing (SAST, DAST); Secure Deployment
Malware Analysis | Malware Types & Behavior; Static Analysis; Dynamic Analysis; Sandboxing; Reverse Engineering Basics; Packers & Obfuscation; Indicators of Compromise; Malware Detection Techniques
Cyber Law & Ethics | Cybercrime Types; PECA 2016 (Pakistan); Data Protection & Privacy; Intellectual Property Online; Digital Evidence Law; Professional Ethics in Computing; International Cyber Law; Ethical Hacking Rules
Security Operations & Incident Response | Security Operations Center (SOC); SIEM & Log Analysis; Incident Response Life Cycle; Threat Detection; Containment & Eradication; Threat Intelligence; Vulnerability Management; Post-Incident Review
Web Technologies | HTML & CSS; Responsive Design; JavaScript Fundamentals; DOM & Events; Server-Side Scripting; Forms & Validation; Working with Databases; Web Hosting & Deployment
System Administration | Linux Basics & Shell; User & Group Management; File Permissions; Process & Service Management; Networking Configuration; Backup & Recovery; Windows Server & Active Directory; Automation with Scripts
IT Project Management | Project Initiation & Charter; Scope Management; Time Management & Scheduling; Cost Estimation; Risk Management; Quality Management; Stakeholder Communication; Project Closure
Enterprise Systems | Enterprise Resource Planning (ERP); Business Process Modeling; Supply Chain Management Systems; Customer Relationship Management; Enterprise Architecture; System Integration; ERP Implementation; Enterprise Data Management
E-Commerce | E-Commerce Business Models; Online Payment Systems; E-Commerce Security; Digital Marketing; Website Design for E-Commerce; Mobile Commerce; Logistics & Fulfillment; Legal & Ethical Issues
Circuit Analysis | Ohm's Law & Kirchhoff's Laws; Nodal & Mesh Analysis; Thevenin & Norton Theorems; Superposition & Source Transformation; Capacitors & Inductors; First-Order RC & RL Circuits; AC Circuits & Phasors; AC Power Analysis
Electronic Devices & Circuits | Semiconductor Physics; PN Junction Diodes; Diode Circuits & Rectifiers; Zener Diodes & Regulation; Bipolar Junction Transistors; BJT Biasing & Amplifiers; MOSFETs; Operational Amplifiers
Signals & Systems | Signal Classification; Basic Signal Operations; LTI Systems & Convolution; Fourier Series; Fourier Transform; Laplace Transform; Z-Transform; Sampling Theorem
Microprocessors & Microcontrollers | Microprocessor Architecture (8086); Instruction Set & Assembly; Memory Interfacing; I/O Interfacing; Interrupts; Microcontroller Architecture (AVR/ARM); Timers & Counters; Serial Communication (UART, SPI, I2C)
Computer Architecture | Instruction Set Architecture; Performance Metrics; Datapath & Control; Pipelining; Pipeline Hazards; Memory Hierarchy & Caches; Virtual Memory; Multiprocessors
Embedded Systems | Embedded System Design; Microcontroller Programming; GPIO, Timers & Interrupts; Sensors & Actuators; Communication Protocols; Real-Time Operating Systems; Power Management; IoT Applications
VLSI Design | CMOS Technology; MOS Transistor Theory; CMOS Inverter; Combinational Logic Design; Sequential Logic Design; Layout & Design Rules; Timing & Power; Verilog HDL
Digital Signal Processing | Discrete-Time Signals & Systems; Z-Transform; Discrete Fourier Transform; Fast Fourier Transform; FIR Filter Design; IIR Filter Design; Sampling & Quantization; DSP Applications
Electrical Machines | Magnetic Circuits; Transformers; DC Generators; DC Motors; Induction Motors; Synchronous Generators; Synchronous Motors; Special Machines
Electromagnetic Field Theory | Vector Analysis; Coulomb's Law & Electric Fields; Gauss's Law; Electric Potential; Magnetostatics; Maxwell's Equations; Electromagnetic Waves; Transmission Lines
Control Systems | Transfer Functions; Block Diagrams & Signal Flow Graphs; Time Response Analysis; Stability & Routh-Hurwitz; Root Locus; Frequency Response & Bode Plots; Nyquist Criterion; PID Controllers
Power Systems Analysis | Per-Unit System; Transmission Line Parameters; Load Flow Analysis; Symmetrical Faults; Symmetrical Components; Unsymmetrical Faults; Power System Stability; Economic Dispatch
Power Electronics | Power Semiconductor Devices; Uncontrolled Rectifiers; Controlled Rectifiers; DC-DC Converters; Inverters; AC Voltage Controllers; PWM Techniques; Applications in Drives
Communication Systems | Signals & Spectra; Amplitude Modulation; Frequency & Phase Modulation; Noise in Communication Systems; Sampling & Pulse Modulation; Digital Modulation (ASK, FSK, PSK); Multiplexing; Information Theory Basics
Power Distribution & Utilization | Distribution System Layout; Feeders & Substations; Voltage Regulation; Power Factor Improvement; Illumination Engineering; Electric Heating & Welding; Electric Traction; Protection Devices
Differential Equations | First-Order Differential Equations; Exact Equations & Integrating Factors; Second-Order Linear Equations; Method of Undetermined Coefficients; Variation of Parameters; Laplace Transform Methods; Series Solutions; Systems of Differential Equations
Engineering Drawing | Drawing Instruments & Lettering; Geometric Construction; Orthographic Projection; Isometric Projection; Sectional Views; Dimensioning; Auxiliary Views; Introduction to AutoCAD
Engineering Statics | Force Vectors; Equilibrium of a Particle; Moments & Couples; Equilibrium of Rigid Bodies; Trusses & Frames; Centroids & Center of Gravity; Moments of Inertia; Friction
Engineering Dynamics | Kinematics of Particles; Kinetics of Particles: Newton's Laws; Work & Energy; Impulse & Momentum; Kinematics of Rigid Bodies; Kinetics of Rigid Bodies; Vibrations; Relative Motion
Mechanics of Materials | Stress & Strain; Axial Loading; Torsion; Shear Force & Bending Moment Diagrams; Bending Stresses; Shear Stresses in Beams; Deflection of Beams; Columns & Buckling
Thermodynamics | Thermodynamic Systems & Properties; Properties of Pure Substances; First Law of Thermodynamics; Second Law of Thermodynamics; Entropy; Power Cycles (Otto, Diesel, Rankine); Refrigeration Cycles; Gas Mixtures
Fluid Mechanics | Fluid Properties; Fluid Statics & Manometry; Buoyancy; Fluid Kinematics; Bernoulli's Equation; Momentum Equation; Flow in Pipes; Dimensional Analysis
Heat & Mass Transfer | Conduction; Fins & Extended Surfaces; Transient Conduction; Forced Convection; Natural Convection; Radiation; Heat Exchangers; Mass Transfer Basics
Machine Design | Design Process & Factors of Safety; Failure Theories; Fatigue; Shafts; Keys & Couplings; Bearings; Gears; Springs & Fasteners
Manufacturing Processes | Casting; Forming Processes; Machining: Turning & Milling; Welding & Joining; Powder Metallurgy; Plastics Processing; Non-Traditional Machining; CNC & Automation
Mechanics of Machines | Mechanisms & Linkages; Velocity & Acceleration Analysis; Cams; Gear Trains; Flywheels; Balancing of Masses; Governors; Gyroscopes
Refrigeration & Air Conditioning | Vapor Compression Cycle; Refrigerants; Absorption Refrigeration; Psychrometry; Cooling Load Calculation; Air Distribution & Ducts; AC Systems; Heat Pumps
Internal Combustion Engines | Engine Classification; Air-Standard Cycles; Fuels & Combustion; Fuel Injection; Ignition Systems; Engine Performance; Cooling & Lubrication; Emissions Control
Surveying | Chain & Tape Surveying; Leveling; Theodolite & Angles; Traversing; Contouring; Tacheometry; Total Station & GPS; Curves
Engineering Geology | Minerals & Rocks; Weathering; Geological Structures (Folds, Faults); Earthquakes; Groundwater; Site Investigation; Landslides; Geology for Dams & Tunnels
Structural Analysis | Determinacy & Stability; Analysis of Trusses; Influence Lines; Deflections: Virtual Work; Moment Distribution Method; Slope Deflection Method; Matrix Stiffness Method; Arches & Cables
Reinforced Concrete Design | Properties of Concrete & Steel; Working Stress vs Ultimate Strength Design; Flexural Design of Beams; Shear Design; One-Way & Two-Way Slabs; Columns; Footings; Development Length & Detailing
Soil Mechanics | Soil Formation & Classification; Phase Relationships; Permeability & Seepage; Effective Stress; Compaction; Consolidation; Shear Strength; Bearing Capacity
Transportation Engineering | Highway Planning; Geometric Design of Roads; Traffic Engineering; Pavement Materials; Flexible Pavement Design; Rigid Pavement Design; Railway Engineering; Airport Engineering
Hydrology & Water Resources | Hydrologic Cycle; Precipitation & Rainfall Analysis; Evaporation & Infiltration; Runoff & Hydrographs; Flood Routing; Groundwater Hydrology; Reservoirs & Dams; Irrigation Engineering
Steel Structures | Properties of Steel; Tension Members; Compression Members; Beams; Bolted Connections; Welded Connections; Plate Girders; Design Codes (AISC)
Construction Management | Construction Planning; Scheduling: CPM & PERT; Cost Estimation & Quantity Surveying; Contracts & Tendering; Equipment Management; Quality Control; Safety Management; Project Control
Environmental Engineering | Water Quality Parameters; Water Treatment; Wastewater Treatment; Solid Waste Management; Air Pollution & Control; Noise Pollution; Environmental Impact Assessment; Sanitation & Plumbing
Chemical Process Principles | Units & Dimensions; Material Balances without Reaction; Material Balances with Reaction; Recycle, Bypass & Purge; Energy Balances; Gases, Vapors & Humidity; Phase Equilibrium Basics; Process Flow Diagrams
Organic Chemistry | Structure & Bonding; Nomenclature; Isomerism & Stereochemistry; Alkanes, Alkenes & Alkynes; Aromatic Compounds; Alcohols, Ethers & Phenols; Aldehydes & Ketones; Carboxylic Acids & Derivatives; Reaction Mechanisms (SN1, SN2, E1, E2)
Chemical Reaction Engineering | Reaction Kinetics; Rate Laws; Batch Reactors; CSTR Design; Plug Flow Reactors; Multiple Reactions; Non-Isothermal Reactors; Catalysis
Mass Transfer Operations | Diffusion; Mass Transfer Coefficients; Distillation; Absorption & Stripping; Liquid-Liquid Extraction; Drying; Humidification; Crystallization
Process Control | Process Dynamics; Laplace Transforms; First- & Second-Order Systems; Feedback Control; PID Controllers; Stability Analysis; Controller Tuning; Instrumentation
Plant Design & Economics | Process Design Steps; Equipment Selection & Sizing; Cost Estimation; Profitability Analysis; Plant Location & Layout; Safety & HAZOP; Optimization; Environmental Considerations
Petroleum Refining | Crude Oil Composition; Distillation of Crude; Catalytic Cracking; Hydrotreating; Reforming; Alkylation & Isomerization; Product Blending; Refinery Economics
Architectural Design Studio | Design Process; Site Analysis; Space Planning; Form & Composition; Design Concepts; Residential Design; Public Building Design; Presentation & Critique
Architectural Drawing & Graphics | Orthographic Drawings; Plans, Sections & Elevations; Axonometric Projection; Perspective Drawing; Rendering Techniques; Sketching; Scale & Dimensioning; Model Making
History of Architecture | Ancient Architecture (Egypt, Greece, Rome); Islamic Architecture; Mughal Architecture; Gothic & Renaissance; Modern Movement; Postmodernism; Contemporary Architecture; Architecture of Pakistan
Building Construction | Foundations; Masonry Walls; Floors & Roofs; Stairs; Doors & Windows; Damp Proofing; Finishes; Construction Details
Building Materials | Bricks & Blocks; Stone; Cement & Concrete; Steel; Timber; Glass; Finishing Materials; Sustainable Materials
Structures for Architects | Loads on Buildings; Structural Systems; Beams & Columns; Trusses; Frames; Foundations; Long-Span Structures; Earthquake-Resistant Design
Environmental Design & Building Services | Climate & Comfort; Passive Solar Design; Daylighting; Natural Ventilation; Acoustics; HVAC Systems; Plumbing & Drainage; Electrical & Fire Safety
Urban Design & Planning | Urban Form; Land Use Planning; Urban Transport; Public Spaces; Housing; Zoning & Regulations; Sustainable Cities; Urban Renewal
Professional Practice & Building Codes | Role of the Architect; Contracts & Agreements; Fee Structures; Building Codes & Bylaws; Project Management; Ethics; Specifications; Pakistan Council of Architects & Town Planners
Computer-Aided Design (CAD & BIM) | AutoCAD 2D Drafting; 3D Modeling; Revit & BIM Basics; Layers & Templates; Rendering; Construction Documents; Collaboration in BIM; Plotting & Output
Principles of Management | Functions of Management (POLC); Evolution of Management Thought; Planning & Decision Making; Organizing & Organizational Structure; Leadership; Motivation Theories; Controlling; Management Ethics & Social Responsibility
Financial Accounting | Accounting Equation; Journal Entries & Ledgers; Trial Balance; Adjusting Entries; Income Statement & Balance Sheet; Cash Flow Statement; Depreciation Methods; Inventory Valuation (FIFO, Weighted Average)
Business Mathematics | Ratios & Proportions; Percentages & Discounts; Simple & Compound Interest; Annuities; Linear Equations & Break-Even Analysis; Matrices; Functions & Graphs; Basic Differentiation for Business
Business Communication | Communication Process; Business Letters & Emails; Memos & Reports; Presentation Skills; Meetings & Minutes; Job Applications & CVs; Interview Skills; Intercultural Communication
Principles of Marketing | Marketing Concept & Environment; Consumer Behavior; Segmentation, Targeting & Positioning; Product & Branding; Pricing Strategies; Distribution Channels; Promotion Mix; Digital Marketing
Microeconomics | Demand & Supply; Elasticity; Consumer Behavior & Utility; Indifference Curves; Production & Costs; Perfect Competition; Monopoly; Monopolistic Competition & Oligopoly
Macroeconomics | National Income Accounting (GDP); Aggregate Demand & Supply; Consumption & Investment; Money & Banking; Inflation; Unemployment; Fiscal Policy; Monetary Policy
Business Statistics | Data Collection & Presentation; Measures of Central Tendency; Measures of Dispersion; Probability; Probability Distributions; Sampling; Hypothesis Testing; Correlation & Regression
Organizational Behavior | Individual Behavior & Personality; Perception & Attitudes; Motivation; Groups & Teams; Leadership; Power & Politics; Conflict & Negotiation; Organizational Culture & Change
Human Resource Management | HR Planning; Job Analysis; Recruitment & Selection; Training & Development; Performance Appraisal; Compensation & Benefits; Employee Relations; Labour Laws
Financial Management | Time Value of Money; Financial Statement Analysis; Risk & Return; Bond & Stock Valuation; Capital Budgeting (NPV, IRR); Cost of Capital; Working Capital Management; Dividend Policy
Cost & Management Accounting | Cost Concepts & Classification; Material, Labour & Overheads; Job & Process Costing; Activity-Based Costing; Cost-Volume-Profit Analysis; Budgeting; Standard Costing & Variances; Decision Making & Relevant Costs
Operations Management | Operations Strategy; Forecasting; Process Design; Capacity Planning; Facility Location & Layout; Inventory Management; Quality Management & Six Sigma; Supply Chain Management
Business Law | Law of Contract; Sale of Goods Act; Partnership Act; Negotiable Instruments; Company Law Basics; Agency; Consumer Protection; Intellectual Property
Strategic Management | Vision, Mission & Objectives; External Analysis (PESTEL, Porter's Five Forces); Internal Analysis & Resources; SWOT Analysis; Business-Level Strategy; Corporate-Level Strategy; Strategy Implementation; Strategic Control
Entrepreneurship | Entrepreneurial Mindset; Opportunity Recognition; Business Models & Lean Canvas; Feasibility Analysis; Business Plan; Financing a Venture; Marketing for Startups; Legal Forms of Business
Business Research Methods | Research Process; Problem Formulation; Literature Review; Research Design; Sampling; Questionnaire Design; Data Analysis; Research Report Writing
Corporate Finance | Financial Goals of the Firm; Time Value of Money; Capital Budgeting; Cost of Capital; Capital Structure; Dividend Policy; Working Capital; Mergers & Acquisitions
Intermediate Financial Accounting | Conceptual Framework (IFRS); Revenue Recognition; Property, Plant & Equipment; Intangible Assets; Inventories (IAS 2); Leases; Provisions & Contingencies; Consolidated Statements Basics
Auditing | Audit Concepts & Types; Audit Planning; Internal Control; Audit Evidence; Audit Sampling; Audit of Assets & Liabilities; Audit Reports; Professional Ethics
Taxation | Income Tax Ordinance 2001 Basics; Residential Status; Heads of Income; Salary Income; Business Income; Capital Gains; Sales Tax; Tax Returns & Assessment
Financial Statement Analysis | Financial Statements Overview; Horizontal & Vertical Analysis; Liquidity Ratios; Profitability Ratios; Solvency Ratios; Cash Flow Analysis; DuPont Analysis; Forecasting
Investment Analysis & Portfolio Management | Investment Environment; Risk & Return; Portfolio Theory (Markowitz); CAPM; Bond Valuation; Equity Valuation; Efficient Market Hypothesis; Derivatives Basics
Islamic Banking & Finance | Principles of Islamic Finance; Riba & Gharar; Murabaha; Ijarah; Musharakah & Mudarabah; Sukuk; Takaful; Islamic Banking in Pakistan
Financial Markets & Institutions | Financial System Overview; Money Markets; Capital Markets; Commercial Banks; Central Banking (SBP); Insurance Companies; Mutual Funds; Pakistan Stock Exchange
Intermediate Microeconomics | Consumer Choice; Revealed Preference; Production Theory; Cost Minimization; Market Structures; Game Theory; General Equilibrium; Welfare Economics
Intermediate Macroeconomics | IS-LM Model; Aggregate Demand & Supply; Phillips Curve; Economic Growth (Solow Model); Open Economy (Mundell-Fleming); Consumption Theories; Investment Theories; Business Cycles
Mathematical Economics | Functions in Economics; Equilibrium Analysis; Matrix Algebra; Comparative Statics; Optimization; Constrained Optimization (Lagrange); Integration in Economics; Dynamic Analysis
Econometrics | Simple Linear Regression; Multiple Regression; Hypothesis Testing in Regression; Dummy Variables; Multicollinearity; Heteroscedasticity; Autocorrelation; Time Series Basics
Development Economics | Measuring Development; Theories of Growth & Development; Poverty & Inequality; Population & Development; Human Capital; Agriculture & Industrialization; Foreign Aid & Debt; Sustainable Development
International Economics | Comparative Advantage; Heckscher-Ohlin Model; Trade Policy & Tariffs; Balance of Payments; Exchange Rates; Open Economy Macroeconomics; WTO & Trade Agreements; Globalization
Monetary Economics | Functions of Money; Demand for Money; Money Supply; Central Banking; Monetary Policy Tools; Interest Rates; Inflation Targeting; Monetary Policy in Pakistan
Public Finance | Role of Government; Public Goods & Externalities; Taxation Principles; Tax Incidence; Public Expenditure; Budget Deficits & Debt; Fiscal Federalism; Pakistan's Fiscal System
Pakistan Economy | Structure of Pakistan's Economy; Agriculture Sector; Industrial Sector; Services Sector; Public Finance & Debt; Trade & Balance of Payments; Inflation & Monetary Policy; Poverty & Human Development
Principles of Commerce | Nature & Scope of Commerce; Forms of Business Organization; Trade: Home & Foreign; Banking Services; Insurance; Transportation; Warehousing; Advertising & Sales Promotion
Banking Law & Practice | Banker & Customer Relationship; Types of Accounts; Negotiable Instruments; Cheques & Crossing; Advances & Securities; Letters of Credit; Banking Companies Ordinance; Anti-Money Laundering
Calculus I | Functions & Graphs; Limits & Continuity; Derivatives & Differentiation Rules; Applications of Derivatives; Optimization; Integrals & Antiderivatives; Fundamental Theorem of Calculus; Applications of Integration
Calculus II | Techniques of Integration; Improper Integrals; Sequences; Infinite Series & Convergence Tests; Power & Taylor Series; Parametric & Polar Curves; Partial Derivatives; Multiple Integrals
Real Analysis | Real Number System; Sequences & Convergence; Cauchy Sequences; Series; Limits & Continuity; Differentiability; Riemann Integration; Uniform Convergence
Abstract Algebra | Groups & Subgroups; Cyclic Groups; Permutation Groups; Cosets & Lagrange's Theorem; Normal Subgroups & Quotient Groups; Homomorphisms & Isomorphisms; Rings & Ideals; Fields
Complex Analysis | Complex Numbers; Analytic Functions; Cauchy-Riemann Equations; Complex Integration; Cauchy's Theorem; Taylor & Laurent Series; Residues; Conformal Mapping
Numerical Analysis | Errors & Approximation; Roots of Equations (Bisection, Newton); Interpolation; Numerical Differentiation; Numerical Integration; Solving Linear Systems; ODEs: Euler & Runge-Kutta; Curve Fitting
Topology | Topological Spaces; Open & Closed Sets; Bases & Subbases; Continuity & Homeomorphisms; Connectedness; Compactness; Separation Axioms; Metric Spaces
Partial Differential Equations | Classification of PDEs; First-Order PDEs; Method of Characteristics; Separation of Variables; Heat Equation; Wave Equation; Laplace Equation; Fourier Series Solutions
Mathematical Methods | Vector Calculus; Matrices & Eigenvalues; Ordinary Differential Equations; Fourier Series; Fourier & Laplace Transforms; Special Functions; Complex Variables; Partial Differential Equations
Mechanics | Vectors & Kinematics; Newton's Laws; Work & Energy; Conservation of Momentum; Rotational Motion; Gravitation; Oscillations; Fluids
Electricity & Magnetism | Electric Charge & Coulomb's Law; Electric Fields & Gauss's Law; Electric Potential; Capacitance; Current & Resistance; Magnetic Fields; Electromagnetic Induction; AC Circuits
Waves & Oscillations | Simple Harmonic Motion; Damped Oscillations; Forced Oscillations & Resonance; Wave Motion; Superposition & Interference; Standing Waves; Sound Waves; Doppler Effect
Thermal & Statistical Physics | Temperature & Heat; Laws of Thermodynamics; Entropy; Kinetic Theory of Gases; Maxwell-Boltzmann Distribution; Partition Function; Bose-Einstein Statistics; Fermi-Dirac Statistics
Modern Physics | Special Relativity; Blackbody Radiation; Photoelectric Effect; Compton Effect; Bohr Model; Wave-Particle Duality; Uncertainty Principle; Nuclear Structure
Quantum Mechanics | Wave Function & Born Interpretation; Schrodinger Equation; Particle in a Box; Harmonic Oscillator; Operators & Observables; Angular Momentum; Hydrogen Atom; Perturbation Theory
Classical Mechanics | Newtonian Mechanics Review; Lagrangian Mechanics; Hamiltonian Mechanics; Central Force Motion; Rigid Body Motion; Small Oscillations; Canonical Transformations; Non-Inertial Frames
Electromagnetic Theory | Electrostatics; Boundary Value Problems; Magnetostatics; Maxwell's Equations; Electromagnetic Waves; Waveguides; Radiation; Relativistic Electrodynamics
Solid State Physics | Crystal Structure; X-Ray Diffraction; Lattice Vibrations & Phonons; Free Electron Theory; Band Theory; Semiconductors; Magnetism in Solids; Superconductivity
Nuclear Physics | Nuclear Properties; Binding Energy; Radioactivity; Alpha, Beta & Gamma Decay; Nuclear Reactions; Fission & Fusion; Nuclear Models; Radiation Detection
Electronics | Semiconductors; Diodes & Applications; Transistors; Amplifiers; Operational Amplifiers; Oscillators; Digital Electronics; Power Supplies
General Chemistry | Atomic Structure; Periodic Table & Trends; Chemical Bonding; Stoichiometry; States of Matter; Chemical Equilibrium; Acids & Bases; Thermochemistry
Inorganic Chemistry | Atomic Structure & Periodicity; Chemical Bonding Theories; Coordination Compounds; Crystal Field Theory; Main Group Elements; Transition Metals; Organometallic Chemistry; Bioinorganic Chemistry
Physical Chemistry | Gas Laws; Thermodynamics; Chemical Kinetics; Chemical Equilibrium; Electrochemistry; Phase Equilibria; Surface Chemistry; Quantum Chemistry Basics
Analytical Chemistry | Errors & Statistical Analysis; Gravimetric Analysis; Titrimetric Analysis; Acid-Base Titrations; Redox Titrations; Spectrophotometry; Chromatography; Electroanalytical Methods
Biochemistry | Biomolecules Overview; Amino Acids & Proteins; Enzymes & Kinetics; Carbohydrates; Lipids & Membranes; Nucleic Acids; Metabolism: Glycolysis & Krebs Cycle; Oxidative Phosphorylation; Vitamins & Hormones
Spectroscopy | Electromagnetic Spectrum; UV-Visible Spectroscopy; Infrared Spectroscopy; NMR Spectroscopy; Mass Spectrometry; Atomic Absorption Spectroscopy; Fluorescence; Structure Elucidation
Polymer Chemistry | Polymer Classification; Addition Polymerization; Condensation Polymerization; Molecular Weight of Polymers; Polymer Properties; Copolymers; Polymer Processing; Biodegradable Polymers
Environmental Chemistry | Atmospheric Chemistry; Air Pollutants; Water Chemistry; Water Pollution; Soil Chemistry; Green Chemistry; Toxic Chemicals; Waste Management
Industrial Chemistry | Unit Operations; Fertilizers; Cement; Glass & Ceramics; Soaps & Detergents; Petrochemicals; Paints & Pigments; Sugar & Pulp Industry
Cell Biology | Cell Theory & Cell Types; Cell Membrane & Transport; Cell Organelles; Cytoskeleton; Cell Cycle; Mitosis & Meiosis; Cell Signaling; Apoptosis
Genetics | Mendelian Inheritance; Chromosomes & Linkage; Gene Mapping; Mutations; Population Genetics; Sex-Linked Inheritance; Pedigree Analysis; Extranuclear Inheritance
Microbiology | History & Scope of Microbiology; Bacterial Structure; Microbial Growth; Sterilization & Disinfection; Microbial Genetics; Viruses; Fungi & Parasites; Antimicrobial Agents
Molecular Biology | DNA Structure; DNA Replication; Transcription; Translation; Gene Regulation; DNA Repair; Recombination; Molecular Techniques (PCR, Blotting)
Genetic Engineering | Restriction Enzymes; Cloning Vectors; Recombinant DNA Technology; Gene Libraries; PCR; DNA Sequencing; Transgenic Organisms; CRISPR & Gene Editing
Immunology | Innate Immunity; Adaptive Immunity; Antigens & Antibodies; Major Histocompatibility Complex; T Cells & B Cells; Complement System; Hypersensitivity; Vaccines
Bioinformatics | Biological Databases; Sequence Alignment; BLAST; Multiple Sequence Alignment; Phylogenetics; Protein Structure Prediction; Genomics; Bioinformatics Tools
Fermentation Technology | Microbial Growth Kinetics; Fermentation Media; Fermenter Design; Sterilization; Batch & Continuous Fermentation; Downstream Processing; Industrial Products; Scale-Up
Plant Biotechnology | Plant Tissue Culture; Micropropagation; Somatic Embryogenesis; Plant Transformation; Transgenic Crops; Molecular Markers; Plant Breeding; Biosafety
Biostatistics | Descriptive Statistics; Probability; Probability Distributions; Sampling; Hypothesis Testing; t-tests & ANOVA; Chi-Square Test; Correlation & Regression
Gross Anatomy | Upper Limb; Lower Limb; Thorax; Abdomen; Pelvis & Perineum; Head & Neck; Neuroanatomy; Histology & Embryology
Physiology | Cell Physiology; Blood; Nerve & Muscle; Cardiovascular System; Respiratory System; Renal Physiology; Gastrointestinal Physiology; Endocrinology; Neurophysiology
Pathology | Cell Injury & Adaptation; Inflammation; Healing & Repair; Hemodynamic Disorders; Neoplasia; Immunopathology; Infectious Diseases; Genetic Disorders
Pharmacology | Pharmacokinetics; Pharmacodynamics; Autonomic Nervous System Drugs; Cardiovascular Drugs; CNS Drugs; Antimicrobials; Anticancer Drugs; Endocrine Drugs
Community Medicine | Epidemiology; Biostatistics; Communicable Disease Control; Non-Communicable Diseases; Nutrition; Maternal & Child Health; Environmental Health; Health Systems in Pakistan
Forensic Medicine | Legal Procedures; Death & Postmortem Changes; Injuries & Wounds; Firearm Injuries; Asphyxia; Sexual Offences; Toxicology; Medical Ethics & Law
Medicine | Cardiology; Respiratory Medicine; Gastroenterology; Nephrology; Endocrinology; Neurology; Infectious Diseases; Haematology
Surgery | Wound Healing; Shock & Fluid Management; Trauma; Gastrointestinal Surgery; Breast Surgery; Urology; Orthopaedics; Surgical Infections
Obstetrics & Gynaecology | Antenatal Care; Normal Labour; Complications of Pregnancy; Postpartum Care; Menstrual Disorders; Infertility; Gynaecological Cancers; Contraception
Paediatrics | Growth & Development; Neonatology; Nutrition & Malnutrition; Immunization; Infectious Diseases in Children; Respiratory Disorders; Congenital Heart Disease; Paediatric Emergencies
Ophthalmology | Anatomy of the Eye; Refractive Errors; Conjunctiva & Cornea; Cataract; Glaucoma; Retina; Ocular Trauma; Squint
ENT | Ear Anatomy & Hearing; Otitis Media; Hearing Loss; Nose & Sinuses; Epistaxis; Pharynx & Tonsils; Larynx; Head & Neck Tumours
Pharmaceutical Chemistry | Drug Design Principles; Structure-Activity Relationship; Analgesics; Antibiotics; Antihistamines; CNS Drugs; Cardiovascular Drugs; Drug Metabolism
Pharmaceutics | Dosage Forms; Physical Pharmacy; Tablets; Capsules; Liquid Dosage Forms; Parenterals; Semisolids; Biopharmaceutics & Pharmacokinetics
Pharmacognosy | Crude Drugs; Classification of Natural Drugs; Alkaloids; Glycosides; Tannins; Volatile Oils; Herbal Medicine; Quality Control of Herbal Drugs
Pharmaceutical Analysis | Errors in Analysis; Titrimetric Methods; Spectroscopic Methods; Chromatography; Electrochemical Methods; Pharmacopoeial Standards; Stability Testing; Validation
Clinical Pharmacy | Patient Counseling; Drug Interactions; Adverse Drug Reactions; Therapeutic Drug Monitoring; Rational Drug Use; Pharmacotherapy of Common Diseases; Clinical Trials; Evidence-Based Medicine
Hospital Pharmacy | Hospital Pharmacy Organization; Drug Distribution Systems; Inventory Control; Formulary Management; Sterile Compounding; Pharmacy & Therapeutics Committee; Drug Information Services; Medication Safety
Pharmacy Law & Ethics | Drugs Act 1976; DRAP Regulations; Pharmacy Council of Pakistan; Drug Licensing; Controlled Substances; Professional Ethics; Good Pharmacy Practice; Patient Rights
Fundamentals of Nursing | Nursing Process; Vital Signs; Infection Control; Patient Hygiene; Medication Administration; Wound Care; Patient Safety; Documentation
Adult Health Nursing | Care of Cardiovascular Patients; Respiratory Disorders; Gastrointestinal Disorders; Renal Disorders; Endocrine Disorders; Neurological Disorders; Perioperative Nursing; Pain Management
Paediatric Nursing | Growth & Development; Care of the Newborn; Immunization; Common Childhood Illnesses; Nutrition; Paediatric Medication Dosage; Family-Centered Care; Child Protection
Mental Health Nursing | Mental Health Concepts; Therapeutic Communication; Anxiety Disorders; Mood Disorders; Schizophrenia; Substance Abuse; Crisis Intervention; Psychopharmacology
Community Health Nursing | Primary Health Care; Epidemiology; Health Education; Maternal & Child Health; Communicable Disease Control; Home Visits; Environmental Health; Health Programs in Pakistan
Midwifery | Anatomy of Pregnancy; Antenatal Care; Normal Labour & Delivery; Postnatal Care; Newborn Care; Complications of Labour; Family Planning; Breastfeeding
Nursing Leadership & Management | Leadership Theories; Management Functions; Staffing & Scheduling; Delegation; Quality Improvement; Conflict Management; Ethics & Legal Issues; Change Management
Kinesiology | Planes & Axes of Movement; Joint Structure & Function; Muscle Function; Shoulder Complex; Elbow & Hand; Hip & Knee; Ankle & Foot; Posture & Gait
Biomechanics | Kinematics; Kinetics; Forces & Levers; Joint Mechanics; Muscle Mechanics; Gait Analysis; Spine Biomechanics; Tissue Mechanics
Exercise Physiology | Energy Systems; Cardiovascular Responses to Exercise; Respiratory Responses; Muscle Physiology in Exercise; Training Principles; Fatigue; Exercise Testing; Exercise Prescription
Musculoskeletal Physical Therapy | Assessment & Special Tests; Fractures; Arthritis; Spinal Disorders; Sports Injuries; Manual Therapy; Therapeutic Exercise; Post-Surgical Rehabilitation
Neurological Physical Therapy | Neuroanatomy Review; Stroke Rehabilitation; Spinal Cord Injury; Parkinson's Disease; Multiple Sclerosis; Cerebral Palsy; Balance & Coordination; Neuroplasticity
Cardiopulmonary Physical Therapy | Cardiopulmonary Assessment; Chest Physiotherapy; Breathing Exercises; Cardiac Rehabilitation; Pulmonary Rehabilitation; ICU Physiotherapy; Airway Clearance; Ventilator Basics
Electrotherapy | Basics of Electricity in Therapy; TENS; Interferential Therapy; Ultrasound Therapy; Shortwave Diathermy; Laser Therapy; Muscle Stimulation; Safety & Contraindications
Introduction to Psychology | Schools of Psychology; Research Methods; Biological Bases of Behavior; Sensation & Perception; Learning: Classical & Operant Conditioning; Memory; Motivation & Emotion; Personality
Developmental Psychology | Theories of Development; Prenatal Development; Infancy; Cognitive Development (Piaget); Social & Emotional Development; Adolescence; Adulthood; Aging
Social Psychology | Social Cognition; Attitudes & Persuasion; Conformity & Obedience; Group Behavior; Prejudice & Discrimination; Aggression; Prosocial Behavior; Interpersonal Attraction
Cognitive Psychology | Attention; Perception; Memory Models; Working Memory; Language; Problem Solving; Decision Making; Intelligence
Biological Psychology | Neurons & Neurotransmitters; Nervous System Structure; Brain Structures; Endocrine System; Sleep; Hunger & Thirst; Emotion; Brain Plasticity
Research Methods in Psychology | Scientific Method; Variables & Hypotheses; Experimental Designs; Correlational Research; Surveys & Questionnaires; Sampling; Research Ethics; APA Report Writing
Abnormal Psychology | Defining Abnormality; DSM-5 Classification; Anxiety Disorders; Mood Disorders; Schizophrenia; Personality Disorders; Substance-Related Disorders; Treatment Approaches
Psychological Assessment | Principles of Assessment; Reliability; Validity; Test Construction; Intelligence Testing; Personality Testing; Projective Tests; Clinical Interviews
Personality Psychology | Psychoanalytic Theory (Freud); Neo-Freudians; Trait Theories (Big Five); Humanistic Theories; Behavioral Theories; Social-Cognitive Theories; Biological Approaches; Personality Assessment
Counseling Psychology | Counseling Process; Counseling Skills; Person-Centered Approach; Cognitive Behavioral Therapy; Career Counseling; Group Counseling; Crisis Counseling; Ethics in Counseling
Clinical Psychology | Clinical Assessment; Diagnosis & Case Formulation; Psychotherapy Approaches; CBT Techniques; Child Clinical Psychology; Health Psychology; Clinical Ethics; Evidence-Based Practice
Organizational Psychology | Job Analysis; Personnel Selection; Performance Appraisal; Training; Work Motivation; Job Satisfaction; Leadership; Occupational Stress
Introduction to Literature | Literary Genres; Elements of Fiction; Poetic Devices; Drama Elements; Literary Periods; Close Reading; Figurative Language; Writing about Literature
Introduction to Linguistics | Nature of Language; Phonetics; Phonology; Morphology; Syntax; Semantics; Pragmatics; Language Acquisition
Phonetics & Phonology | Speech Organs; Consonants; Vowels; IPA Transcription; Phonemes & Allophones; Syllable Structure; Stress & Intonation; Connected Speech
Morphology & Syntax | Morphemes; Word Formation Processes; Inflection & Derivation; Phrase Structure; Sentence Types; Transformational Grammar; X-Bar Theory; Clauses
Poetry | Elements of Poetry; Metre & Rhyme; Elizabethan Poetry; Metaphysical Poets; Romantic Poets; Victorian Poetry; Modern Poetry; Poetic Analysis
Drama | Greek Tragedy; Shakespearean Tragedy; Shakespearean Comedy; Restoration Drama; Modern Drama; Theatre of the Absurd; Elements of Drama; Dramatic Analysis
Novel | Rise of the Novel; Victorian Novel; Modern Novel; Narrative Techniques; Characterization; Postcolonial Novel; Stream of Consciousness; Novel Analysis
Literary Criticism & Theory | Classical Criticism (Plato, Aristotle); New Criticism; Structuralism; Post-Structuralism & Deconstruction; Marxist Criticism; Feminist Criticism; Postcolonial Theory; Reader-Response Theory
Sociolinguistics | Language & Society; Language Variation; Dialects & Accents; Code-Switching; Bilingualism; Language & Gender; Language Planning; Language in Pakistan
Discourse Analysis | Discourse vs Text; Cohesion & Coherence; Speech Act Theory; Conversation Analysis; Critical Discourse Analysis; Genre Analysis; Politeness Theory; Multimodal Discourse
Pakistani Literature in English | Pakistani Poetry in English; Pakistani Fiction; Partition Literature; Themes of Identity; Diaspora Writing; Major Pakistani Writers; Women Writers; Contemporary Trends
English Language Teaching | Language Learning Theories; Teaching Methods (Grammar-Translation, CLT); Teaching Listening & Speaking; Teaching Reading & Writing; Teaching Grammar & Vocabulary; Lesson Planning; Classroom Management; Language Assessment
Introduction to Mass Communication | Communication Process; Functions of Mass Media; Print Media; Electronic Media; New Media; Media & Society; Media Effects; Media in Pakistan
Communication Theories | Models of Communication; Agenda-Setting Theory; Framing; Uses & Gratifications; Cultivation Theory; Spiral of Silence; Two-Step Flow; Normative Theories of the Press
News Reporting & Writing | News Values; News Sources; Inverted Pyramid; Leads & Headlines; Interviewing; Beat Reporting; Investigative Reporting; Writing for Online News
Editing & Design | Copy Editing; Headline Writing; Rewriting; Page Layout; Typography; Photo Editing; Style Guides; Digital Editing
Broadcast Journalism | Radio News Writing; TV News Writing; Scriptwriting; Anchoring & Presentation; Field Reporting; Camera Basics; Video Editing; Live Broadcasting
Advertising | Advertising Concepts; Advertising Agencies; Target Audience; Creative Strategy; Copywriting; Media Planning; Digital Advertising; Advertising Ethics
Public Relations | PR Concepts; PR Process (RACE); Media Relations; Corporate Communication; Crisis Communication; Event Management; Digital PR; PR Ethics
Media Laws & Ethics | Freedom of Expression; PEMRA Regulations; Defamation Law; Copyright; Press Council; Code of Ethics; Privacy; Contempt of Court
Digital & Social Media | Social Media Platforms; Content Strategy; Audience Analytics; Influencer Marketing; Search Engine Optimization; Digital Storytelling; Online Journalism; Misinformation & Fact-Checking
Documentary & Film Production | Pre-Production; Scriptwriting; Cinematography; Lighting; Sound Recording; Editing; Documentary Styles; Distribution
Media Research Methods | Research Process; Content Analysis; Surveys; Focus Groups; Audience Research; Sampling; Data Analysis; Research Report Writing
Introduction to International Relations | Nature & Scope of IR; State & Sovereignty; National Power; National Interest; Balance of Power; Foreign Policy; International System; Globalization
Introduction to Political Science | State & Its Elements; Sovereignty; Forms of Government; Political Ideologies; Constitution; Democracy; Political Parties; Rights & Liberty
Theories of International Relations | Realism; Neorealism; Liberalism; Neoliberalism; Constructivism; Marxism; Feminist Theory; English School
Foreign Policy of Pakistan | Determinants of Foreign Policy; Pakistan-India Relations; Pakistan-China Relations; Pakistan-US Relations; Pakistan-Afghanistan Relations; Relations with the Muslim World; Kashmir Issue; Recent Developments
International Organizations | League of Nations; United Nations System; UN Security Council; IMF & World Bank; WTO; Regional Organizations (SAARC, ASEAN); OIC; NGOs
International Law | Sources of International Law; Subjects of International Law; Recognition of States; State Responsibility; Law of Treaties; Law of the Sea; Diplomatic Immunity; International Courts
Diplomacy | Evolution of Diplomacy; Diplomatic Methods; Negotiation; Bilateral & Multilateral Diplomacy; Public Diplomacy; Economic Diplomacy; Vienna Convention; Diplomatic Practice
Global Political Economy | Theories of IPE; International Trade; International Finance; Multinational Corporations; Development & Dependency; Global Economic Institutions; Globalization; Regional Integration
Conflict Resolution & Peace Studies | Nature of Conflict; Conflict Analysis; Negotiation & Mediation; Peacekeeping; Peacebuilding; Terrorism; Arms Control; Case Studies
Strategic & Security Studies | Concepts of Security; Deterrence; Nuclear Strategy; Non-Traditional Security; Terrorism & Counterterrorism; Arms Race; Regional Security; Pakistan's Security Policy
Regional Politics of South Asia | South Asian Region; India-Pakistan Relations; Afghanistan; China's Role; Bangladesh & Sri Lanka; SAARC; Water Disputes; Regional Connectivity (CPEC)
Legal System of Pakistan | Sources of Law; Court Structure; Judicial Review; Legal Profession; Legislation Process; Islamic Provisions; Federal Shariat Court; Alternative Dispute Resolution
Law of Contract | Offer & Acceptance; Consideration; Capacity to Contract; Free Consent; Void & Voidable Contracts; Performance of Contracts; Breach & Remedies; Quasi-Contracts
Law of Torts | Nature of Tort; Negligence; Nuisance; Trespass; Defamation; Vicarious Liability; Strict Liability; Defences & Remedies
Constitutional Law of Pakistan | Constitutional History; Fundamental Rights; Principles of Policy; Federal Structure; Parliament; Executive; Judiciary; Constitutional Amendments
Criminal Law | General Principles of Criminal Liability; Mens Rea & Actus Reus; General Exceptions; Offences against the Body; Offences against Property; Offences against the State; Abetment & Conspiracy; Punishments
Islamic Jurisprudence | Sources of Islamic Law; Quran & Sunnah; Ijma & Qiyas; Schools of Thought; Maqasid al-Shariah; Ijtihad; Islamic Family Law; Islamic Law in Pakistan
Law of Property | Concept of Property; Transfer of Property Act; Sale; Mortgage; Lease; Gift; Easements; Registration
Civil Procedure Code | Jurisdiction of Courts; Res Judicata; Institution of Suits; Pleadings; Summons; Judgment & Decree; Appeals; Execution
Criminal Procedure Code | Classes of Courts; Arrest; FIR & Investigation; Bail; Charge; Trial Procedures; Appeals & Revision; Maintenance
Law of Evidence | Qanun-e-Shahadat Order 1984; Relevancy of Facts; Admissions & Confessions; Documentary Evidence; Oral Evidence; Burden of Proof; Examination of Witnesses; Presumptions
Company Law | Formation of Company; Memorandum & Articles; Prospectus; Share Capital; Directors; Meetings; Winding Up; SECP Regulations
Labour & Employment Law | Industrial Relations; Trade Unions; Employment Contracts; Wages; Workplace Safety; Social Security; Labour Courts; Termination of Employment
Legal Drafting & Pleadings | Principles of Drafting; Plaints; Written Statements; Petitions; Affidavits; Contracts Drafting; Deeds; Legal Notices
"""
