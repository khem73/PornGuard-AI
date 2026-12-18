# V029 Text Classification Learning Guide

1. Webpage text extraction reads visible DOM text and skips hidden and
   sensitive elements.
2. Visible text differs from all DOM text because hidden, script, style, and
   form content are excluded.
3. Unicode normalization (NFKC) makes text consistent.
4. Tokenization splits text into words using Unicode letter/number classes.
5. TF-IDF turns tokens into weighted numbers.
6. Training a linear classifier means finding weights that separate categories.
7. Exporting model coefficients means saving vocabulary, IDF, and weights.
8. Running inference in JavaScript means applying the same normalization,
   tokenization, TF-IDF, and weights in the browser.
9. Python/JavaScript parity means both produce identical features for the
   same input.
10. A benign demonstration classifier is not an adult-content detector.
11. Dataset licensing matters because training and redistribution require
    rights.
12. A real task-specific classifier needs licensed data, evaluation, and
    approval.