## Simple Circuit Simulator in Skynet

This example names core HDL features for a minimal gate-level simulator.
It covers wire, reg, always blocks, assign statements, and module ports.
Basic gates include and, or, not with propagation delay modeled as queues.
Inputs drive combinational logic; outputs update on event triggers.
No synthesis, only event-driven evaluation matching Verilog subset.
Add flip-flops via posedge clk sensitivity for sequential examples.
Keep netlist small to stay under t3.micro limits during test runs.
