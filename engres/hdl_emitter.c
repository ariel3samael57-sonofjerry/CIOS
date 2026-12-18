/* Simple HDL emitter for a finite state machine.
 * Generates a minimal Verilog module representing the FSM.
 * Intended for testnet (ENGRES) use only.
 */

#include <stdio.h>
#include <stddef.h>

/* Emit a Verilog FSM.
 * Parameters:
 *   out          - output FILE stream
 *   module_name  - name of the generated module
 *   states       - array of state names (null‑terminated strings)
 *   n_states     - number of states
 *   inputs       - array of input signal names
 *   n_inputs     - number of inputs
 *   outputs      - array of output signal names
 *   n_outputs    - number of outputs
 *   trans        - transition table: each entry is
 *                  { current_state, input_condition, next_state }
 *   n_trans      - number of transitions
 *
 * The emitter assumes all signals are 1‑bit and uses a simple
 * one‑hot encoding for states.
 */
void emit_fsm_verilog(FILE *out,
                      const char *module_name,
                      const char **states, size_t n_states,
                      const char **inputs, size_t n_inputs,
                      const char **outputs, size_t n_outputs,
                      const char *trans[][3], size_t n_trans)
{
    size_t i;

    fprintf(out, "module %s (\n", module_name);
    for (i = 0; i < n_inputs; ++i) {
        fprintf(out, "    input %s%s\n", inputs[i], (i + 1 < n_inputs || n_outputs) ? "," : "");
    }
    for (i = 0; i < n_outputs; ++i) {
        fprintf(out, "    output reg %s%s\n", outputs[i], (i + 1 < n_outputs) ? "," : "");
    }
    fprintf(out, ");\n\n");

    /* State encoding (one‑hot) */
    fprintf(out, "    typedef enum logic [%zu:0] {\n", n_states - 1);
    for (i = 0; i < n_states; ++i) {
        fprintf(out, "        %s = %zu%s\n", states[i], (size_t)1 << i, (i + 1 < n_states) ? "," : "");
    }
    fprintf(out, "    } state_t;\n\n");

    fprintf(out, "    state_t state, next_state;\n\n");

    /* State register */
    fprintf(out, "    always @(posedge clk) begin\n");
    fprintf(out, "        state <= next_state;\n");
    fprintf(out, "    end\n\n");

    /* Next‑state logic */
    fprintf(out, "    always @* begin\n");
    fprintf(out, "        next_state = state; // default stay\n");
    for (i = 0; i < n_trans; ++i) {
        const char *cur = trans[i][0];
        const char *cond = trans[i][1];
        const char *next = trans[i][2];
        fprintf(out,
                "        if (state == %s && %s) next_state = %s;\n",
                cur, cond, next);
    }
    fprintf(out, "    end\n\n");

    /* Output logic (placeholder: all outputs zero) */
    fprintf(out, "    always @* begin\n");
    for (i = 0; i < n_outputs; ++i) {
        fprintf(out, "        %s = 0;\n", outputs[i]);
    }
    fprintf(out, "    end\n\n");

    fprintf(out, "endmodule\n");
}

/* End of hdl_emitter.c */
