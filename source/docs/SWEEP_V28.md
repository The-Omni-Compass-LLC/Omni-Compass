# The omni-v28 sweep: every field's controllers, simulators, tests, traces and meters

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Nothing on this page is a result.** Written on the founder's order of 25 December 2026 ("I want it all ... if I don't keep asking you, you don't keep finding"), so the whole list is down before it is built. The rule is in `tools/sweep_v28.py`; the Kubernetes managers are swept in `docs/MANAGERS_V28.md` (96 found) and are not repeated here.

| Status | Entries |
|---|---:|
| in | 17 |
| build | 84 |
| build on GitHub | 6 |
| hardware | 8 |
| out | 7 |
| **total** | **122** |

## Standard applications (layer 2)

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| standard test | Online Boutique | Google | online shop, 10 services | 10 pieces | in |
| standard test | TeaStore | SPEC Research Group | online tea shop, 5 services | 5 pieces | in |
| standard test | Sock Shop | Weaveworks | online sock shop, 8 services | 8 pieces | in |
| standard test | DeathStarBench Hotel Reservation | Cornell University | hotel search and booking, 8 services | 8 pieces | in |
| standard test | DeathStarBench Social Network | Cornell University | posts and timelines, 13 services | 13 pieces | in |
| standard test | DeathStarBench Media | Cornell University | movie reviews, 14 services | 14 pieces | in |
| standard test | Train-Ticket | Fudan University | train search and booking, 41 services | 41 pieces | in |
| standard test | KEDA layer: OpenMessaging consumers and 3 functions | OpenMessaging Benchmark; the stack | queue consumers and functions | 4 pieces | in |
| standard test | OpenTelemetry Demo (Astronomy Shop) | OpenTelemetry (CNCF) | online telescope shop with Kafka, 18 web services | out: the founder's cap of 1,385 (25 December); forked from Online Boutique, a second copy of a kept shop, and outside the preregistration | out |
| standard test | Bookinfo | Istio | book pages, reviews (3 versions), ratings: 6 web deployments | out: the founder's cap of 1,385 (25 December); a service-mesh routing sample, not a performance benchmark; outside the preregistration | out |
| standard test | Stan's Robot Shop | Instana / IBM | online robot shop, 8 web services | out: the founder's cap of 1,385 (25 December); its images are unpinned (latest), so a run is not reproducible; outside the preregistration | out |
| standard test | Acme Air | IBM (blueperf) | airline booking (five repositories, one Helm chart each) | out: the founder's cap of 1,385 (25 December); outside the preregistration; it would displace a kept application | out |
| standard test | Spring PetClinic (cloud) | Spring / VMware | vet clinic, 4 Java web services | out: the founder's cap of 1,385 (25 December); its files lack its databases and its image names are unresolved placeholders; outside the preregistration | out |
| standard test | eShop | Microsoft (.NET) | online shop | out: its maker publishes no Kubernetes files (it deploys through .NET Aspire); eShopOnContainers, which had them, is archived | out |

## Standard tests and loads

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| standard test | CloudSuite: Web Search, Data Caching, Data Serving, Web Serving, Media Streaming, In-Memory, Graph and Data Analytics | EPFL | the datacenter benchmark suite; Web Search is an Apache Solr search engine | loads on the organism; their services join layer 2 | build |
| standard test | TailBench (Xapian, Masstree, Moses, Sphinx, img-dnn, Silo, Shore) | MIT | response-time-critical apps, a search engine among them | loads; services join layer 2 | build |
| standard test | muSuite (HDSearch, Router, Set Algebra, Recommend) | University of Michigan | search and recommendation microservices | loads; services join layer 2 | build |
| standard test | BenchBase: TPC-C, TPC-H, YCSB, Twitter, Wikipedia, Epinions and more | CMU (formerly OLTPBench) | the open harness for the database standards; TPC-C is the order-entry (ordering) test | loads on the data layer | build |
| standard test | HammerDB (TPROC-C, TPROC-H) | TPC-Council hosted, open source | the most used open database benchmark | loads on the data layer | build |
| standard test | pgbench, sysbench, YCSB, memtier_benchmark, Kafka's perf tools | PostgreSQL; Akopytov; Yahoo; Redis | the data-store tests of the register | loads; already run in the register | in |
| standard test | HiBench | Intel | Spark and Hadoop jobs: sort, terasort, wordcount, pagerank, k-means | batch loads | build |
| standard test | ClusterLoader2 | Kubernetes SIG Scalability | Kubernetes' own official scale test | control-plane load at 10, 100, 1,000 copies | build |
| standard test | kube-burner | CNCF | Kubernetes load and churn tool | control-plane load | build |
| standard test | MLPerf Inference and Training reference workloads | MLCommons | the AI standard: Llama 2 70B, BERT, ResNet-50, Stable Diffusion and more | AI loads on the cards; named as reference workloads (MLPerf's name needs a submission) | hardware |
| standard test | GuideLLM | vLLM project (Red Hat) | LLM serving load and sweep | AI serving load | build |
| standard test | inference-perf | Kubernetes SIGs | LLM serving load generator | AI serving load | build |
| standard test | WfCommons workflow instances (Montage, Epigenomics, 1000Genome and more) | WfCommons (USC ISI and partners) | the standard scientific-workflow benchmark instances | batch and HPC loads | build |

## Public traces

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| public trace | Wikipedia page views | Wikimedia | web demand | drives the web layer | in |
| public trace | Azure Functions 2019 | Microsoft | function invocations | drives the function layer | in |
| public trace | Alibaba cluster 2018 | Alibaba | batch and online co-located jobs | drives the batch layer | in |
| public trace | Google cluster 2011 | Google | a day of Borg job submissions | drives the data and queue layers | in |
| public trace | Google Borg 2019 (ClusterData2019) | Google | eight Borg cells, a month | drives the batch and web layers | build |
| public trace | Alibaba microservices 2021 and 2022 | Alibaba | microservice call graphs and demand | drives layer 2 | build |
| public trace | Alibaba GPU traces (PAI 2020, 2023) and the LLM inference trace | Alibaba | AI training and serving demand | drives the AI layer | build |
| public trace | Azure VM traces and Azure Functions 2021 | Microsoft | VM and function demand | drives the VM and function layers | build |
| public trace | Azure LLM inference traces 2023 and 2024 | Microsoft | LLM serving requests (prompt and output sizes) | drives the AI serving layer | build |
| public trace | Microsoft Philly; AcmeTrace (Shanghai AI Lab); BurstGPT; Mooncake | Microsoft; Shanghai AI Lab; HKUST(GZ); Moonshot AI | GPU cluster and LLM serving traces | drives the AI layer | build |
| public trace | Parallel Workloads Archive | Hebrew University (Feitelson) | the standard supercomputer job logs | drives the HPC layer | build |

## Data center software (outside Kubernetes)

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | OpenStack Nova scheduler and Watcher | OpenInfra Foundation | the open cloud's placement and its consolidation and power optimizer | their settings join the organism | build on GitHub |
| native controller | Apache Hadoop YARN (Capacity and Fair schedulers) | Apache | the big-data cluster manager | its settings join the organism | build |
| native controller | Kafka Cruise Control | LinkedIn | Kafka's rebalancer | its settings join the organism | build |
| native controller | Flink Kubernetes Operator autoscaler | Apache | the streaming autoscaler | its settings join the organism | build |
| native controller | Spark dynamic allocation | Apache | Spark's executor scaling | its settings join the organism | build |
| native controller | Dask adaptive scaling | Dask | Python cluster scaling | its settings join the organism | build |
| native controller | Ceph (mClock QoS, the balancer, the PG autoscaler) | Ceph Foundation | the open storage system's own controllers | their settings join the organism | build on GitHub |
| native controller | Proxmox VE and libvirt/KVM (with Linux KSM) | Proxmox; libvirt | virtual machines and their memory sharing | their settings join the organism | build on GitHub |
| native controller | SONiC | Linux Foundation | the open switch OS of the big data centers | its settings join the organism | hardware |
| native controller | FRRouting; Linux traffic control (fq_codel, BBR) | FRR; Linux | routing and queueing | their settings join the organism | build |
| standard simulator | OpenDC | TU Delft | data center simulator | the data center families run on it | build |
| standard simulator | CloudSim Plus | CloudSim Plus project (from Melbourne's CloudSim) | cloud data center simulator | the cloud families run on it | build |
| out | HashiCorp Nomad | HashiCorp | cluster scheduler | out: its licence (BSL) is not open source | out |

## Data stores inside the applications

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | MongoDB (WiredTiger cache), memcached, Redis, MySQL, PostgreSQL, Cassandra, RabbitMQ in the 7 apps | their makers | the apps' own data layers, running in the stack today | their settings (cache size, connections, prefetch, compaction pace) join the organism | build |

## Cooling, buildings and facility

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | ASHRAE Guideline 36 sequences (in the Modelica Buildings Library) | ASHRAE; LBNL | the standard high-performance HVAC control sequences | their settings join the organism; the native under Omni for every cooling family | build |
| native controller | Eclipse VOLTTRON | PNNL / Eclipse | building and grid control platform | its settings join the organism | build |
| standard simulator | EnergyPlus (with OpenStudio) | US DOE | the standard building energy simulator, data center rooms included | the cooling and building families run on it | build |
| standard simulator | Modelica Buildings Library (OpenModelica) | LBNL; Open Source Modelica Consortium | chillers, cooling towers, data center rooms | the cooling families run on it | build |
| standard test | BOPTEST | IBPSA Project 1 / NREL | the building-control standard test, with its own baseline controllers and scores | a test of the cooling families | build on GitHub |
| standard simulator | Sinergym | University of Granada | EnergyPlus as a control environment, data center rooms included | the cooling families run on it | build |
| standard simulator | SustainDC (DCRL-Green) | HPE | data center cooling, load shifting and batteries together (NeurIPS 2024) | the facility families run on it | build |
| standard simulator | CityLearn | University of Texas | buildings and batteries on a grid | already a runner (tools/run_citylearn.py) | in |
| standard simulator | LC-Opt | Oak Ridge National Laboratory | liquid cooling of the Frontier supercomputer (Modelica) | the liquid cooling family, once its code is public | build |

## Electrical, energy and the grid

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | OpenEMS | OpenEMS Association | energy management: batteries, solar, EV chargers | its settings join the organism | build |
| native controller | EVerest; CitrineOS | LF Energy | EV charging stack; charger network management (OCPP) | their settings join the organism | build |
| native controller | OpenLEADR | LF Energy | demand response (OpenADR) | its settings join the organism | build |
| native controller | foxBMS | Fraunhofer IISB | battery management system | its settings join the organism | build |
| native controller | SEAPATH | LF Energy | substation protection and control platform | its settings join the organism | hardware |
| standard simulator | pandapower | Fraunhofer IEE; University of Kassel | power grid simulator | already a runner (tools/run_pandapower.py) | in |
| standard simulator | SimBench; OpenDSS; GridLAB-D; PyPSA; Dynawo; GridCal | Kassel; EPRI; PNNL; KIT/TU Berlin; RTE (LF Energy); eRoots | the standard grid models and simulators | the grid families run on them | build |
| standard simulator | HELICS | PNNL / NREL / LLNL | grid co-simulation | ties the grid and facility simulators into one body | build |
| standard simulator | PyBaMM | PyBaMM (Oxford and partners) | battery physics | the battery families run on it | build |

## The chip and the server

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | NVIDIA NVML (power limit, clocks), GPU Operator, DCGM | NVIDIA | the card's own controls and meter | in the organism (the card's 5 settings) | in |
| native controller | AMD SMI / ROCm SMI power cap | AMD | the AMD card's own controls | its settings join the organism | hardware |
| native controller | Linux cpufreq governors, intel_pstate and amd-pstate EPP, powercap RAPL, thermal governors | Linux | the processor's own power and heat controls | their settings join the organism | build |
| native controller | Linux cgroups v2 (cpu.max, memory.high), Intel RDT (cache and memory bandwidth), kubelet CPU and Topology Manager | Linux; Intel; Kubernetes | the host's own sharing controls | their settings join the organism | build |
| native controller | GEOPM | Intel | HPC power manager | its settings join the organism | build |
| native controller | Variorum | LLNL | vendor-neutral power control | its settings join the organism | build |
| native controller | Redfish power capping (OpenBMC) | DMTF; OpenBMC | the server's management board power cap | its settings join the organism | hardware |
| native controller | tuned | Red Hat | host tuning profiles | its settings join the organism | build |
| standard simulator | gem5; SST | gem5 project; Sandia | processor and system architecture simulators | the chip families run on them | build |
| standard simulator | GPGPU-Sim / Accel-Sim with AccelWattch | UBC; Purdue | GPU simulator with its power model | the GPU families run on it | build |
| standard simulator | McPAT; HotSpot | HP Labs; University of Virginia | chip power and chip heat models | the chip power and heat families run on them | build |
| meter | Kepler; Scaphandre | CNCF; Hubblo | energy per pod and per process | the harness reads them | build |

## Supercomputers (HPC)

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | Slurm (with its power saving) | SchedMD | the scheduler of most of the world's supercomputers | its settings join the organism | build |
| native controller | HTCondor | University of Wisconsin | high-throughput scheduler (LIGO, the Open Science Grid) | its settings join the organism | build |
| native controller | Flux | LLNL | next-generation HPC resource manager, with job power management | its settings join the organism | build |
| native controller | OpenPBS | Altair (open source) | HPC scheduler | its settings join the organism | build |
| standard simulator | Batsim; SimGrid | Inria | HPC scheduling simulators | the HPC families run on them | build |

## AI computing

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | SGLang | SGLang project (LMSYS) | LLM serving engine | its settings join the organism | hardware |
| native controller | NVIDIA Triton Inference Server; TensorRT-LLM | NVIDIA (open source) | model serving and LLM engine | their settings join the organism | hardware |
| native controller | Ray Serve autoscaling | Anyscale / Ray | model serving autoscaler | its settings join the organism | build |
| native controller | TorchElastic; DeepSpeed; Megatron-LM | PyTorch; Microsoft; NVIDIA | elastic and distributed training | their settings join the organism | hardware |
| standard simulator | Vidur | Microsoft Research | LLM inference simulator | the AI serving families run on it | build |
| standard simulator | ASTRA-sim | Georgia Tech, Meta, Intel | distributed training simulator | the AI training families run on it | build |

## Robotics and vehicles

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | ROS 2 ros2_control (joint trajectory, PID, diff drive) | Open Robotics / ROS community | the standard robot controllers | their settings join the organism | build |
| native controller | Nav2 (DWB, MPPI, Regulated Pure Pursuit, costmaps) | Open Navigation | the standard robot navigation controllers | their settings join the organism | build |
| native controller | MoveIt 2 | PickNik / ROS | arm motion planning | its settings join the organism | build |
| native controller | Open-RMF | Open Robotics | robot fleet and traffic manager | its settings join the organism | build |
| native controller | Aulis (VDA 5050) | Fraunhofer IML | open fleet control for AGVs and AMRs | its settings join the organism | build |
| native controller | Autoware; Apollo | Autoware Foundation; Baidu | autonomous driving stacks | their settings join the organism | build on GitHub |
| native controller | PX4; ArduPilot (copter, plane, rover, boat) | Dronecode; ArduPilot | flight and vehicle controllers | their settings join the organism | build |
| standard simulator | MuJoCo | Google DeepMind | robot physics | already a runner (tools/run_mujoco.py) | in |
| standard simulator | Gazebo; Drake; Webots; PyBullet | Open Robotics; Toyota Research Institute; Cyberbotics; Bullet | robot simulators | the robot families run on them | build |
| standard simulator | CARLA | CVC Barcelona | driving simulator (with the CARLA-Autoware bridge) | the vehicle families run on it | build on GitHub |
| standard test | robosuite; Meta-World; RLBench; the BARN navigation challenge | Stanford and partners; Stanford/Berkeley; Imperial; UT Austin | standard robot tasks | tests of the robot families | build |

## Aviation, rocketry and space

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | NASA F Prime | NASA JPL | flight software framework (flew on the Ingenuity Mars helicopter) | its settings join the organism | build |
| native controller | NASA core Flight System (cFS) and NOS3 | NASA Goddard | satellite flight software and its software-only simulator | their settings join the organism | build |
| standard simulator | Basilisk | University of Colorado (AVS Lab) | spacecraft dynamics and control | the spacecraft family runs on it | build |
| standard simulator | NASA 42; NASA GMAT; NASA Trick; Orekit | NASA Goddard; NASA; NASA JSC; CS GROUP | attitude, mission and flight dynamics | the spacecraft family runs on them | build |
| standard simulator | JSBSim (FlightGear) | JSBSim project | aircraft flight dynamics | the aviation family runs on it | build |
| standard simulator | RocketPy; OpenRocket | RocketPy Team; OpenRocket | rocket trajectory | the rocket body runs on them | build |

## Astrophysics computing

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | Pegasus; PanDA; Parsl | USC ISI; BNL/CERN; Argonne/UChicago | scientific workflow managers (LIGO used Pegasus; Rubin uses PanDA) | their settings join the organism | build |
| standard test | Rubin Observatory LSST Science Pipelines; Montage; PyCBC; CASA | Rubin Observatory; Caltech/IPAC; LIGO community; NRAO | telescope image processing, mosaics, gravitational-wave search, radio astronomy | real science jobs as loads | build |
| standard test | GADGET-4; Athena++; Enzo | MPA Garching; Princeton; Enzo community | cosmology and astrophysical fluid simulations | supercomputer jobs as loads | build |

## Industrial, water and process

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | OpenPLC; Eclipse 4diac; Beremiz | OpenPLC project; Eclipse; Beremiz | PLC runtimes (IEC 61131, IEC 61499) | their settings join the organism | build |
| standard simulator | Tennessee Eastman process (NIST code, Modelica TEprocess) | Eastman Chemical (1993); NIST | the standard chemical-plant control benchmark | the process families run on it | build |
| standard simulator | BSM1 / BSM2 (wastewater) | IWA | the standard wastewater control benchmark | the water family runs on it | build |
| standard simulator | EPANET; WNTR | US EPA; Sandia | water network simulators | the water family runs on them | build |

## Telecom and networks

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| native controller | O-RAN SC near-real-time and non-real-time RIC (xApps, rApps) | O-RAN Software Community | the radio network's controllers: traffic steering, cell sleep | their settings join the organism | build |
| native controller | OpenAirInterface; srsRAN; Open5GS; free5GC | OAI Alliance; SRS; Open5GS; free5GC | open 4G/5G radio and core | their settings join the organism | build |
| standard simulator | ns-3 (with ns-O-RAN) | ns-3 consortium | the standard network simulator | the network and radio families run on it | build |

## Transport, agriculture

| Kind | Name | Maker | What it is | Goes in as | Status |
|---|---|---|---|---|---|
| standard simulator | SUMO (with sumo-rl and RESCO) | Eclipse / DLR | the standard traffic simulator and signal-control benchmarks | the transport families run on it | build |
| standard simulator | AquaCrop-OSPy; DSSAT | FAO; DSSAT Foundation | crop and irrigation models | the agriculture family runs on them | build |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
