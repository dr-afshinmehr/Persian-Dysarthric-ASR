# Architecture

```text
PDSDS card sheet / UA-Speech mapping
                |
                v
       Canonical local manifest
                |
      +---------+---------+
      |                   |
 PDSDS split          UA split
 card-grouped         B1+B3 / B2
      |                   |
      +---------+---------+
                v
       Audio QC / derivatives
                |
       speaker-specific run
                |
          HuBERT encoder
                |
            CTC head
                |
         raw hypothesis
                |
      optional text-only LLM review
                |
     separate post-processed output
                |
       WER / CER / error analysis
```

The model interface is replaceable. HuBERT-CTC is the first baseline; future models may be plugged into the same manifest, preprocessing, training, inference and evaluation interfaces. The framework intentionally does not lock the dissertation into HuBERT.
