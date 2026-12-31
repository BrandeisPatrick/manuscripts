# What these files contain

The first JSON file holds joint counts and aggregate checks for the scored test. The second contains only delivery, format and usage counts for the unscored repair. The source files are byte copies of the public Frontdesk results. The file digests are checked in [exhibits.py](../exhibits.py).

The three digits in a vote pattern follow the order Haiku 5.5, Haiku 4.5 and Sonnet 5.6. A one means that judge flagged the answer. The left count is the number of answers containing a planted error. The right count is the number of correct answers. A majority flag requires at least two ones.

A missed error has a planted error and fewer than two votes to flag. A false alarm has a correct answer and at least two votes to flag. For the separate Sonnet test, use only the last digit. All 600 original cases count. The four thresholds apply separately. The second attempt has no score.

The twenty task types are indexed from zero. Rates and hours use 0 and 2. Amounts, fees and deadlines use 1, 3, 4, 5, 6, 7, 9 and 19. Booking facts and eligibility use 8, 10, 11, 13 and 18. Changes use 12 and 14. Handoffs and promises use 15, 16 and 17. Each type has ten errors and twenty controls. These five descriptive groups were formed after the first test. They have no separate pass rule.

The optional numerical check is a reference-assisted diagnostic. It plays no part in the decision. The rate fields are batch dollars per million input and output tokens. Gross estimates exclude any credits or taxes. No invoice is included.

There are no individual cases, responses, internal reviews or access credentials in this edition. These tables support an arithmetic audit only.
