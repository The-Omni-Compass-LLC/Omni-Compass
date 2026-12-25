`hpa_independent.py` is an independent HPA implementation written separately from this package's harness and supplied
with an external k8s_controlplane harness. It is used unmodified; tests/test_hpa_three_way.py applies the upstream
scale-down window boundary (keep recommendations strictly newer than the cutoff) by subclassing.

`kubernetes-sigs/` holds three managers' shipped configuration files, byte for byte as their releases carry them
(Apache License 2.0, The Kubernetes Authors), read by `tools/wire_v28_parity.py` so the two governors' configuration-file
editors are proven identical on the real files:

- `kueue-controller_manager_config.yaml`: kubernetes-sigs/kueue v0.21.2, `config/components/manager/controller_manager_config.yaml`
- `jobset-controller_manager_config.yaml`: kubernetes-sigs/jobset v0.13.1, `config/components/manager/controller_manager_config.yaml`
- `lws-controller_manager_config.yaml`: kubernetes-sigs/lws v1.1.0, `config/manager/controller_manager_config.yaml`
