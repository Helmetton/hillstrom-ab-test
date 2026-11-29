# Hillstrom data source

Kevin Hillstrom published the MineThatData Email Analytics and Data Mining Challenge on March 20, 2008. The randomized retail experiment assigned 64,000 customers across three arms and tracked visits, purchases, and spend for two weeks. The author's publication provides the CSV for the challenge. Its redistribution terms are unclear, so this project downloads a local copy during setup. [Original publication](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) · [March 2008 archive](https://blog.minethatdata.com/2008/03/?m=1).

## Download and verify

From the repository root, run `python download_data.py`. The script fetches the public mirror, restores the original CRLF line endings, and verifies the following SHA-256 before writing `data/hillstrom.csv`.

```text
0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece
```

The verified CSV is 3,964,977 bytes. A rerun verifies any existing local file and leaves it in place. [Original CSV URL](https://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv) · [Pinned public mirror](https://github.com/W-Tran/uplift-modelling/blob/0b9b1787a33a0f67bd66dda6910b08fa67c1564d/data/hillstrom/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv) · [TensorFlow Datasets checksum record](https://raw.githubusercontent.com/tensorflow/datasets/master/tensorflow_datasets/recommendation/hillstrom/checksums.tsv).

## Data grain

The CSV contains 64,000 rows and 12 columns. Each row describes one customer, including their assigned campaign group and two-week outcomes. The CSV has no customer ID field.
