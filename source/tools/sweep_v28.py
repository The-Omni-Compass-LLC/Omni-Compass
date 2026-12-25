#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 sweep: every field's open-source native controllers, standard simulators, standard tests, public traces
and meters, written down at once (the founder's order of 25 December 2026: "I want it all ... if I don't keep asking you,
you don't keep finding"), so the list is whole before it is built and nothing waits to be asked for.

  python3 tools/sweep_v28.py            write v28/sweep_v28.csv and docs/SWEEP_V28.md
  python3 tools/sweep_v28.py --check    fail if either file differs from this list

The rule, written before the build:
  in the sweep   public, open-source code (an OSI licence), maintained or the field's fixed reference, and the field's own
                 standard or in wide use in it; and one of: a native controller (it moves capacity, pace, placement,
                 admission, power or temperature in normal running), a standard simulator or testbed (the field's own
                 model of a body the tower holds as our own model), a standard test or load, a public trace, a meter
  out            closed or paid code (it can be studied, never run: docs/MANAGERS_V28.md, the paid list), a licence that
                 is not open source, a project retired by its own foundation
  goes in as     controller: its documented settings join the organism by the manager rule (tools/organism_v28.py), within
                 the founder's cap of 1,385 (25 December): a piece goes in only by displacing a less valuable one by the value
                 rule (docs/ORGANISM_V28.md, section 2); simulator: the tower families it models run on it
                 instead of our own model (class S on the field's own simulator); test, load or trace: the harness drives
                 the organism with it; meter: the harness reads it
  status         in (built and in the organism, the stack or the harness today), build (on this machine, $0), build on
                 GitHub (needs a container runtime or more than this machine holds; GitHub's free machines), hardware (needs
                 a card, a robot, a server's management board: the founder's word and price first), out (with the reason)

The Kubernetes managers are swept in docs/MANAGERS_V28.md (96 found, a CNCF landscape sweep) and are not repeated here.
Nothing in this file is a result.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "v28" / "sweep_v28.csv"
MD = ROOT / "docs" / "SWEEP_V28.md"
FIELDS = ["field", "kind", "name", "maker", "what_it_is", "goes_in_as", "status"]

C, SIM, TEST, TRACE, METER = "native controller", "standard simulator", "standard test", "public trace", "meter"
IN, BUILD, GH, HW = "in", "build", "build on GitHub", "hardware"


def E(field, kind, name, maker, what, goes, status):
    return dict(field=field, kind=kind, name=name, maker=maker, what_it_is=what, goes_in_as=goes, status=status)


APPS = "Standard applications (layer 2)"
LOADS = "Standard tests and loads"
TRACES = "Public traces"
DC = "Data center software (outside Kubernetes)"
STORES = "Data stores inside the applications"
COOL = "Cooling, buildings and facility"
ENERGY = "Electrical, energy and the grid"
CHIP = "The chip and the server"
HPC = "Supercomputers (HPC)"
AI = "AI computing"
ROBOT = "Robotics and vehicles"
SPACE = "Aviation, rocketry and space"
ASTRO = "Astrophysics computing"
INDUS = "Industrial, water and process"
TELCO = "Telecom and networks"
OTHER = "Transport, agriculture"

SWEEP = [
    # --- the standard applications: each web service is one more piece (its pod scaler's CPU target)
    E(APPS, TEST, "Online Boutique", "Google", "online shop, 10 services", "10 pieces", IN),
    E(APPS, TEST, "TeaStore", "SPEC Research Group", "online tea shop, 5 services", "5 pieces", IN),
    E(APPS, TEST, "Sock Shop", "Weaveworks", "online sock shop, 8 services", "8 pieces", IN),
    E(APPS, TEST, "DeathStarBench Hotel Reservation", "Cornell University", "hotel search and booking, 8 services", "8 pieces", IN),
    E(APPS, TEST, "DeathStarBench Social Network", "Cornell University", "posts and timelines, 13 services", "13 pieces", IN),
    E(APPS, TEST, "DeathStarBench Media", "Cornell University", "movie reviews, 14 services", "14 pieces", IN),
    E(APPS, TEST, "Train-Ticket", "Fudan University", "train search and booking, 41 services", "41 pieces", IN),
    E(APPS, TEST, "KEDA layer: OpenMessaging consumers and 3 functions", "OpenMessaging Benchmark; the stack", "queue consumers and functions", "4 pieces", IN),
    E(APPS, TEST, "OpenTelemetry Demo (Astronomy Shop)", "OpenTelemetry (CNCF)", "online telescope shop with Kafka, 18 web services", "out: the founder's cap of 1,385 (25 December); forked from Online Boutique, a second copy of a kept shop, and outside the preregistration", "out"),
    E(APPS, TEST, "Bookinfo", "Istio", "book pages, reviews (3 versions), ratings: 6 web deployments", "out: the founder's cap of 1,385 (25 December); a service-mesh routing sample, not a performance benchmark; outside the preregistration", "out"),
    E(APPS, TEST, "Stan's Robot Shop", "Instana / IBM", "online robot shop, 8 web services", "out: the founder's cap of 1,385 (25 December); its images are unpinned (latest), so a run is not reproducible; outside the preregistration", "out"),
    E(APPS, TEST, "Acme Air", "IBM (blueperf)", "airline booking (five repositories, one Helm chart each)", "out: the founder's cap of 1,385 (25 December); outside the preregistration; it would displace a kept application", "out"),
    E(APPS, TEST, "Spring PetClinic (cloud)", "Spring / VMware", "vet clinic, 4 Java web services", "out: the founder's cap of 1,385 (25 December); its files lack its databases and its image names are unresolved placeholders; outside the preregistration", "out"),
    E(APPS, TEST, "eShop", "Microsoft (.NET)", "online shop", "out: its maker publishes no Kubernetes files (it deploys through .NET Aspire); eShopOnContainers, which had them, is archived", "out"),
    # --- the standard tests and loads
    E(LOADS, TEST, "CloudSuite: Web Search, Data Caching, Data Serving, Web Serving, Media Streaming, In-Memory, Graph and Data Analytics", "EPFL", "the datacenter benchmark suite; Web Search is an Apache Solr search engine", "loads on the organism; their services join layer 2", BUILD),
    E(LOADS, TEST, "TailBench (Xapian, Masstree, Moses, Sphinx, img-dnn, Silo, Shore)", "MIT", "response-time-critical apps, a search engine among them", "loads; services join layer 2", BUILD),
    E(LOADS, TEST, "muSuite (HDSearch, Router, Set Algebra, Recommend)", "University of Michigan", "search and recommendation microservices", "loads; services join layer 2", BUILD),
    E(LOADS, TEST, "BenchBase: TPC-C, TPC-H, YCSB, Twitter, Wikipedia, Epinions and more", "CMU (formerly OLTPBench)", "the open harness for the database standards; TPC-C is the order-entry (ordering) test", "loads on the data layer", BUILD),
    E(LOADS, TEST, "HammerDB (TPROC-C, TPROC-H)", "TPC-Council hosted, open source", "the most used open database benchmark", "loads on the data layer", BUILD),
    E(LOADS, TEST, "pgbench, sysbench, YCSB, memtier_benchmark, Kafka's perf tools", "PostgreSQL; Akopytov; Yahoo; Redis", "the data-store tests of the register", "loads; already run in the register", IN),
    E(LOADS, TEST, "HiBench", "Intel", "Spark and Hadoop jobs: sort, terasort, wordcount, pagerank, k-means", "batch loads", BUILD),
    E(LOADS, TEST, "ClusterLoader2", "Kubernetes SIG Scalability", "Kubernetes' own official scale test", "control-plane load at 10, 100, 1,000 copies", BUILD),
    E(LOADS, TEST, "kube-burner", "CNCF", "Kubernetes load and churn tool", "control-plane load", BUILD),
    E(LOADS, TEST, "MLPerf Inference and Training reference workloads", "MLCommons", "the AI standard: Llama 2 70B, BERT, ResNet-50, Stable Diffusion and more", "AI loads on the cards; named as reference workloads (MLPerf's name needs a submission)", HW),
    E(LOADS, TEST, "GuideLLM", "vLLM project (Red Hat)", "LLM serving load and sweep", "AI serving load", BUILD),
    E(LOADS, TEST, "inference-perf", "Kubernetes SIGs", "LLM serving load generator", "AI serving load", BUILD),
    E(LOADS, TEST, "WfCommons workflow instances (Montage, Epigenomics, 1000Genome and more)", "WfCommons (USC ISI and partners)", "the standard scientific-workflow benchmark instances", "batch and HPC loads", BUILD),
    # --- public traces
    E(TRACES, TRACE, "Wikipedia page views", "Wikimedia", "web demand", "drives the web layer", IN),
    E(TRACES, TRACE, "Azure Functions 2019", "Microsoft", "function invocations", "drives the function layer", IN),
    E(TRACES, TRACE, "Alibaba cluster 2018", "Alibaba", "batch and online co-located jobs", "drives the batch layer", IN),
    E(TRACES, TRACE, "Google cluster 2011", "Google", "a day of Borg job submissions", "drives the data and queue layers", IN),
    E(TRACES, TRACE, "Google Borg 2019 (ClusterData2019)", "Google", "eight Borg cells, a month", "drives the batch and web layers", BUILD),
    E(TRACES, TRACE, "Alibaba microservices 2021 and 2022", "Alibaba", "microservice call graphs and demand", "drives layer 2", BUILD),
    E(TRACES, TRACE, "Alibaba GPU traces (PAI 2020, 2023) and the LLM inference trace", "Alibaba", "AI training and serving demand", "drives the AI layer", BUILD),
    E(TRACES, TRACE, "Azure VM traces and Azure Functions 2021", "Microsoft", "VM and function demand", "drives the VM and function layers", BUILD),
    E(TRACES, TRACE, "Azure LLM inference traces 2023 and 2024", "Microsoft", "LLM serving requests (prompt and output sizes)", "drives the AI serving layer", BUILD),
    E(TRACES, TRACE, "Microsoft Philly; AcmeTrace (Shanghai AI Lab); BurstGPT; Mooncake", "Microsoft; Shanghai AI Lab; HKUST(GZ); Moonshot AI", "GPU cluster and LLM serving traces", "drives the AI layer", BUILD),
    E(TRACES, TRACE, "Parallel Workloads Archive", "Hebrew University (Feitelson)", "the standard supercomputer job logs", "drives the HPC layer", BUILD),
    # --- data center software outside Kubernetes
    E(DC, C, "OpenStack Nova scheduler and Watcher", "OpenInfra Foundation", "the open cloud's placement and its consolidation and power optimizer", "their settings join the organism", GH),
    E(DC, C, "Apache Hadoop YARN (Capacity and Fair schedulers)", "Apache", "the big-data cluster manager", "its settings join the organism", BUILD),
    E(DC, C, "Kafka Cruise Control", "LinkedIn", "Kafka's rebalancer", "its settings join the organism", BUILD),
    E(DC, C, "Flink Kubernetes Operator autoscaler", "Apache", "the streaming autoscaler", "its settings join the organism", BUILD),
    E(DC, C, "Spark dynamic allocation", "Apache", "Spark's executor scaling", "its settings join the organism", BUILD),
    E(DC, C, "Dask adaptive scaling", "Dask", "Python cluster scaling", "its settings join the organism", BUILD),
    E(DC, C, "Ceph (mClock QoS, the balancer, the PG autoscaler)", "Ceph Foundation", "the open storage system's own controllers", "their settings join the organism", GH),
    E(DC, C, "Proxmox VE and libvirt/KVM (with Linux KSM)", "Proxmox; libvirt", "virtual machines and their memory sharing", "their settings join the organism", GH),
    E(DC, C, "SONiC", "Linux Foundation", "the open switch OS of the big data centers", "its settings join the organism", HW),
    E(DC, C, "FRRouting; Linux traffic control (fq_codel, BBR)", "FRR; Linux", "routing and queueing", "their settings join the organism", BUILD),
    E(DC, SIM, "OpenDC", "TU Delft", "data center simulator", "the data center families run on it", BUILD),
    E(DC, SIM, "CloudSim Plus", "CloudSim Plus project (from Melbourne's CloudSim)", "cloud data center simulator", "the cloud families run on it", BUILD),
    E(DC, "out", "HashiCorp Nomad", "HashiCorp", "cluster scheduler", "out: its licence (BSL) is not open source", "out"),
    # --- the data stores inside the applications
    E(STORES, C, "MongoDB (WiredTiger cache), memcached, Redis, MySQL, PostgreSQL, Cassandra, RabbitMQ in the 7 apps", "their makers", "the apps' own data layers, running in the stack today", "their settings (cache size, connections, prefetch, compaction pace) join the organism", BUILD),
    # --- cooling, buildings and facility
    E(COOL, C, "ASHRAE Guideline 36 sequences (in the Modelica Buildings Library)", "ASHRAE; LBNL", "the standard high-performance HVAC control sequences", "their settings join the organism; the native under Omni for every cooling family", BUILD),
    E(COOL, C, "Eclipse VOLTTRON", "PNNL / Eclipse", "building and grid control platform", "its settings join the organism", BUILD),
    E(COOL, SIM, "EnergyPlus (with OpenStudio)", "US DOE", "the standard building energy simulator, data center rooms included", "the cooling and building families run on it", BUILD),
    E(COOL, SIM, "Modelica Buildings Library (OpenModelica)", "LBNL; Open Source Modelica Consortium", "chillers, cooling towers, data center rooms", "the cooling families run on it", BUILD),
    E(COOL, TEST, "BOPTEST", "IBPSA Project 1 / NREL", "the building-control standard test, with its own baseline controllers and scores", "a test of the cooling families", GH),
    E(COOL, SIM, "Sinergym", "University of Granada", "EnergyPlus as a control environment, data center rooms included", "the cooling families run on it", BUILD),
    E(COOL, SIM, "SustainDC (DCRL-Green)", "HPE", "data center cooling, load shifting and batteries together (NeurIPS 2024)", "the facility families run on it", BUILD),
    E(COOL, SIM, "CityLearn", "University of Texas", "buildings and batteries on a grid", "already a runner (tools/run_citylearn.py)", IN),
    E(COOL, SIM, "LC-Opt", "Oak Ridge National Laboratory", "liquid cooling of the Frontier supercomputer (Modelica)", "the liquid cooling family, once its code is public", BUILD),
    # --- electrical, energy and the grid
    E(ENERGY, C, "OpenEMS", "OpenEMS Association", "energy management: batteries, solar, EV chargers", "its settings join the organism", BUILD),
    E(ENERGY, C, "EVerest; CitrineOS", "LF Energy", "EV charging stack; charger network management (OCPP)", "their settings join the organism", BUILD),
    E(ENERGY, C, "OpenLEADR", "LF Energy", "demand response (OpenADR)", "its settings join the organism", BUILD),
    E(ENERGY, C, "foxBMS", "Fraunhofer IISB", "battery management system", "its settings join the organism", BUILD),
    E(ENERGY, C, "SEAPATH", "LF Energy", "substation protection and control platform", "its settings join the organism", HW),
    E(ENERGY, SIM, "pandapower", "Fraunhofer IEE; University of Kassel", "power grid simulator", "already a runner (tools/run_pandapower.py)", IN),
    E(ENERGY, SIM, "SimBench; OpenDSS; GridLAB-D; PyPSA; Dynawo; GridCal", "Kassel; EPRI; PNNL; KIT/TU Berlin; RTE (LF Energy); eRoots", "the standard grid models and simulators", "the grid families run on them", BUILD),
    E(ENERGY, SIM, "HELICS", "PNNL / NREL / LLNL", "grid co-simulation", "ties the grid and facility simulators into one body", BUILD),
    E(ENERGY, SIM, "PyBaMM", "PyBaMM (Oxford and partners)", "battery physics", "the battery families run on it", BUILD),
    # --- the chip and the server
    E(CHIP, C, "NVIDIA NVML (power limit, clocks), GPU Operator, DCGM", "NVIDIA", "the card's own controls and meter", "in the organism (the card's 5 settings)", IN),
    E(CHIP, C, "AMD SMI / ROCm SMI power cap", "AMD", "the AMD card's own controls", "its settings join the organism", HW),
    E(CHIP, C, "Linux cpufreq governors, intel_pstate and amd-pstate EPP, powercap RAPL, thermal governors", "Linux", "the processor's own power and heat controls", "their settings join the organism", BUILD),
    E(CHIP, C, "Linux cgroups v2 (cpu.max, memory.high), Intel RDT (cache and memory bandwidth), kubelet CPU and Topology Manager", "Linux; Intel; Kubernetes", "the host's own sharing controls", "their settings join the organism", BUILD),
    E(CHIP, C, "GEOPM", "Intel", "HPC power manager", "its settings join the organism", BUILD),
    E(CHIP, C, "Variorum", "LLNL", "vendor-neutral power control", "its settings join the organism", BUILD),
    E(CHIP, C, "Redfish power capping (OpenBMC)", "DMTF; OpenBMC", "the server's management board power cap", "its settings join the organism", HW),
    E(CHIP, C, "tuned", "Red Hat", "host tuning profiles", "its settings join the organism", BUILD),
    E(CHIP, SIM, "gem5; SST", "gem5 project; Sandia", "processor and system architecture simulators", "the chip families run on them", BUILD),
    E(CHIP, SIM, "GPGPU-Sim / Accel-Sim with AccelWattch", "UBC; Purdue", "GPU simulator with its power model", "the GPU families run on it", BUILD),
    E(CHIP, SIM, "McPAT; HotSpot", "HP Labs; University of Virginia", "chip power and chip heat models", "the chip power and heat families run on them", BUILD),
    E(CHIP, METER, "Kepler; Scaphandre", "CNCF; Hubblo", "energy per pod and per process", "the harness reads them", BUILD),
    # --- supercomputers
    E(HPC, C, "Slurm (with its power saving)", "SchedMD", "the scheduler of most of the world's supercomputers", "its settings join the organism", BUILD),
    E(HPC, C, "HTCondor", "University of Wisconsin", "high-throughput scheduler (LIGO, the Open Science Grid)", "its settings join the organism", BUILD),
    E(HPC, C, "Flux", "LLNL", "next-generation HPC resource manager, with job power management", "its settings join the organism", BUILD),
    E(HPC, C, "OpenPBS", "Altair (open source)", "HPC scheduler", "its settings join the organism", BUILD),
    E(HPC, SIM, "Batsim; SimGrid", "Inria", "HPC scheduling simulators", "the HPC families run on them", BUILD),
    # --- AI computing
    E(AI, C, "SGLang", "SGLang project (LMSYS)", "LLM serving engine", "its settings join the organism", HW),
    E(AI, C, "NVIDIA Triton Inference Server; TensorRT-LLM", "NVIDIA (open source)", "model serving and LLM engine", "their settings join the organism", HW),
    E(AI, C, "Ray Serve autoscaling", "Anyscale / Ray", "model serving autoscaler", "its settings join the organism", BUILD),
    E(AI, C, "TorchElastic; DeepSpeed; Megatron-LM", "PyTorch; Microsoft; NVIDIA", "elastic and distributed training", "their settings join the organism", HW),
    E(AI, SIM, "Vidur", "Microsoft Research", "LLM inference simulator", "the AI serving families run on it", BUILD),
    E(AI, SIM, "ASTRA-sim", "Georgia Tech, Meta, Intel", "distributed training simulator", "the AI training families run on it", BUILD),
    # --- robotics and vehicles
    E(ROBOT, C, "ROS 2 ros2_control (joint trajectory, PID, diff drive)", "Open Robotics / ROS community", "the standard robot controllers", "their settings join the organism", BUILD),
    E(ROBOT, C, "Nav2 (DWB, MPPI, Regulated Pure Pursuit, costmaps)", "Open Navigation", "the standard robot navigation controllers", "their settings join the organism", BUILD),
    E(ROBOT, C, "MoveIt 2", "PickNik / ROS", "arm motion planning", "its settings join the organism", BUILD),
    E(ROBOT, C, "Open-RMF", "Open Robotics", "robot fleet and traffic manager", "its settings join the organism", BUILD),
    E(ROBOT, C, "Aulis (VDA 5050)", "Fraunhofer IML", "open fleet control for AGVs and AMRs", "its settings join the organism", BUILD),
    E(ROBOT, C, "Autoware; Apollo", "Autoware Foundation; Baidu", "autonomous driving stacks", "their settings join the organism", GH),
    E(ROBOT, C, "PX4; ArduPilot (copter, plane, rover, boat)", "Dronecode; ArduPilot", "flight and vehicle controllers", "their settings join the organism", BUILD),
    E(ROBOT, SIM, "MuJoCo", "Google DeepMind", "robot physics", "already a runner (tools/run_mujoco.py)", IN),
    E(ROBOT, SIM, "Gazebo; Drake; Webots; PyBullet", "Open Robotics; Toyota Research Institute; Cyberbotics; Bullet", "robot simulators", "the robot families run on them", BUILD),
    E(ROBOT, SIM, "CARLA", "CVC Barcelona", "driving simulator (with the CARLA-Autoware bridge)", "the vehicle families run on it", GH),
    E(ROBOT, TEST, "robosuite; Meta-World; RLBench; the BARN navigation challenge", "Stanford and partners; Stanford/Berkeley; Imperial; UT Austin", "standard robot tasks", "tests of the robot families", BUILD),
    # --- aviation, rocketry and space
    E(SPACE, C, "NASA F Prime", "NASA JPL", "flight software framework (flew on the Ingenuity Mars helicopter)", "its settings join the organism", BUILD),
    E(SPACE, C, "NASA core Flight System (cFS) and NOS3", "NASA Goddard", "satellite flight software and its software-only simulator", "their settings join the organism", BUILD),
    E(SPACE, SIM, "Basilisk", "University of Colorado (AVS Lab)", "spacecraft dynamics and control", "the spacecraft family runs on it", BUILD),
    E(SPACE, SIM, "NASA 42; NASA GMAT; NASA Trick; Orekit", "NASA Goddard; NASA; NASA JSC; CS GROUP", "attitude, mission and flight dynamics", "the spacecraft family runs on them", BUILD),
    E(SPACE, SIM, "JSBSim (FlightGear)", "JSBSim project", "aircraft flight dynamics", "the aviation family runs on it", BUILD),
    E(SPACE, SIM, "RocketPy; OpenRocket", "RocketPy Team; OpenRocket", "rocket trajectory", "the rocket body runs on them", BUILD),
    # --- astrophysics computing
    E(ASTRO, C, "Pegasus; PanDA; Parsl", "USC ISI; BNL/CERN; Argonne/UChicago", "scientific workflow managers (LIGO used Pegasus; Rubin uses PanDA)", "their settings join the organism", BUILD),
    E(ASTRO, TEST, "Rubin Observatory LSST Science Pipelines; Montage; PyCBC; CASA", "Rubin Observatory; Caltech/IPAC; LIGO community; NRAO", "telescope image processing, mosaics, gravitational-wave search, radio astronomy", "real science jobs as loads", BUILD),
    E(ASTRO, TEST, "GADGET-4; Athena++; Enzo", "MPA Garching; Princeton; Enzo community", "cosmology and astrophysical fluid simulations", "supercomputer jobs as loads", BUILD),
    # --- industrial, water and process
    E(INDUS, C, "OpenPLC; Eclipse 4diac; Beremiz", "OpenPLC project; Eclipse; Beremiz", "PLC runtimes (IEC 61131, IEC 61499)", "their settings join the organism", BUILD),
    E(INDUS, SIM, "Tennessee Eastman process (NIST code, Modelica TEprocess)", "Eastman Chemical (1993); NIST", "the standard chemical-plant control benchmark", "the process families run on it", BUILD),
    E(INDUS, SIM, "BSM1 / BSM2 (wastewater)", "IWA", "the standard wastewater control benchmark", "the water family runs on it", BUILD),
    E(INDUS, SIM, "EPANET; WNTR", "US EPA; Sandia", "water network simulators", "the water family runs on them", BUILD),
    # --- telecom and networks
    E(TELCO, C, "O-RAN SC near-real-time and non-real-time RIC (xApps, rApps)", "O-RAN Software Community", "the radio network's controllers: traffic steering, cell sleep", "their settings join the organism", BUILD),
    E(TELCO, C, "OpenAirInterface; srsRAN; Open5GS; free5GC", "OAI Alliance; SRS; Open5GS; free5GC", "open 4G/5G radio and core", "their settings join the organism", BUILD),
    E(TELCO, SIM, "ns-3 (with ns-O-RAN)", "ns-3 consortium", "the standard network simulator", "the network and radio families run on it", BUILD),
    # --- transport and agriculture
    E(OTHER, SIM, "SUMO (with sumo-rl and RESCO)", "Eclipse / DLR", "the standard traffic simulator and signal-control benchmarks", "the transport families run on it", BUILD),
    E(OTHER, SIM, "AquaCrop-OSPy; DSSAT", "FAO; DSSAT Foundation", "crop and irrigation models", "the agriculture family runs on them", BUILD),
]


def render():
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    for e in SWEEP:
        w.writerow(e)
    counts = {}
    for e in SWEEP:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    out = ["# The omni-v28 sweep: every field's controllers, simulators, tests, traces and meters", "",
           "**Nothing on this page is a result.** Written on the founder's order of 25 December 2026 (\"I want it all ... if I "
           "don't keep asking you, you don't keep finding\"), so the whole list is down before it is built. The rule is in "
           "`tools/sweep_v28.py`; the Kubernetes managers are swept in `docs/MANAGERS_V28.md` (96 found) and are not "
           "repeated here.", "",
           "| Status | Entries |", "|---|---:|"]
    for k in (IN, BUILD, GH, HW, "out"):
        out.append(f"| {k} | {counts.get(k, 0)} |")
    out.append(f"| **total** | **{len(SWEEP)}** |")
    field = None
    for e in SWEEP:
        if e["field"] != field:
            field = e["field"]
            out += ["", f"## {field}", "", "| Kind | Name | Maker | What it is | Goes in as | Status |", "|---|---|---|---|---|---|"]
        out.append(f"| {e['kind']} | {e['name']} | {e['maker']} | {e['what_it_is']} | {e['goes_in_as']} | {e['status']} |")
    sys.path.insert(0, str(ROOT))
    from tools.legal import stamp
    return buf.getvalue(), "\n".join(stamp(out)) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    csv_text, md_text = render()
    if a.check:
        bad = [p for p, t in ((CSV, csv_text), (MD, md_text)) if not p.exists() or p.read_text() != t]
        print("sweep_v28: " + ("OK" if not bad else "differs: " + ", ".join(str(p.relative_to(ROOT)) for p in bad)))
        return 1 if bad else 0
    CSV.write_text(csv_text)
    MD.write_text(md_text)
    print(f"sweep_v28: {len(SWEEP)} entries written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
