# Chapter 1: run Aegis with the hop off

1. From the repository root, with the virtual environment active, run:

   ```bash
   python -m aegis clean --unguarded
   ```

2. Save the printed log.
3. From that log, list every hop. This run has one: `catalog.lookup`. Note whether any field records a gateway trace id, a disposition, or a token count.
4. Write down what the log cannot answer: the cost of the request, the energy of the model, and whether a control plane allowed the lookup.
5. Keep the log. The guarded exercises diff against it.
