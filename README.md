# WebCrawler_Project_Grocer
____________________________________
This test branch is used for the purpose of scraping quotes from quotes.toscrape.com to ensure app constistency and is working as expected.

Issues found:
- Getting docker to use the correct working directory/file

Issues resolved:
- Getting docker to use the correct working directory/file

Goals met:
- Using the correct set of commands to ensure the crawler provides the information and then closing.
- Using MongoDB and its commands to read the data
- Using MongoDB Compass locally to view the scraped data
____________________________________

Using containerisation (Docker) to construct a web crawler using MongoDB, Python, and Scrapy (playwright) to grab grocer data, input this into a dynamic database, and use this for further analysis.

The goal is:

- Understand the layers of file/folder makeup
- How docker uses and accesses these files in the tree
- Understanding the required layout of Docker files for a project
- Understanding the libraries and their requirements
- How to utilise WSL2 and using this to start building with Docker

Once the information has successfully been scraped from a major retailer such as Tesco or Sainsburys i.e. product information and cost - I will then use this as a dummy dataset to create sales, stock updates, corrections and further data analysis such as automation. I will then progress into live dashboard, and connect MongoDB with Excel/Power BI. I can then look at profit/loss, availability, sales forecasting.

Eventually I can also include sentiment analysis with randomised NPS scores of the store on several factors such as cleanliness, availability, customer service and likelihood of returning. 
