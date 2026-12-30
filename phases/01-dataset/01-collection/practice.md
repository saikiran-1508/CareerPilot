# Practice · Repeat the analysis yourself

[Back to the walkthrough](README.md)

Run the six notebook cells first. Make a new cell with the **+** button for each exercise. Predict the result before you press **Shift + Enter**. All snippets read the original data without changing it.

## 1. Why can the same job have three counts?

```python
title = df["Job Title"]
print(title.eq("Data Scientist").sum())
print(title.str.strip().eq("Data Scientist").sum())
print(title.str.strip().str.casefold().eq("data scientist").sum())
```

<details><summary>Compare your answer</summary>

346, 512 and 515. Removing extra spaces matches another 166 rows. Ignoring capitalization adds three. Senior Data Scientist stays separate because we used equality.

</details>

## 2. What if the email must be shorter?

```python
print(words.le(150).sum())
print(words.le(100).sum())
```

<details><summary>Compare your answer</summary>

650 letters fit within 150 words. Only 536 fit within 100. The tighter requirement excludes another 114. A short letter still needs a subject and supporting evidence.

</details>

## 3. Is the employer always consistent?

```python
inspect_row(140, show_letter=True)
check_claim(140, "XYZ Analytics")
check_claim(140, "Swiss Re")
```

<details><summary>Compare your answer</summary>

Both names occur in the letter. Only XYZ Analytics is the hiring company in this example. This is why a simple test for the correct company name is insufficient.

</details>

## 4. How many test rows have a new letter?

```python
new_letters = test.loc[~seen, target]
print(len(new_letters))
```

<details><summary>Compare your answer</summary>

295 rows remain after excluding 54 matches. The tilde flips each boolean. We still need to check for near-duplicates and shared inputs before we claim the remaining examples are independent.

</details>

## 5. Explain it back

Imagine you are reviewing an email that says “I deployed this service on AWS.” The vacancy mentions AWS. The candidate's project only says “built an API.” Explain what the generator should do.

<details><summary>Compare your answer</summary>

Keep the API claim, omit the deployment claim and ask for confirmation if the cloud experience is important. An employer's wish does not establish a candidate's skill.

</details>
