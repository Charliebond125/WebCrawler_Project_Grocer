Morrisons Product Data Pipeline (API-Based Scraper)
Overview

This project documents the discovery and implementation of a fully API-driven product data pipeline for Morrisons groceries.

Instead of relying on browser automation or HTML parsing, the scraper interacts directly with the same backend APIs used by the Morrisons web frontend. This results in a faster, more reliable, and more scalable data collection process.

The work focuses on reverse-engineering the frontend data flow and replacing Playwright-based scraping with a Scrapy-only architecture.

Key Discovery

The Morrisons frontend uses a two-stage API pattern:

1. Product ID Discovery (GET)

Endpoint

/api/webproductpagews/v6/product-pages

Purpose

Returns paginated product UUIDs, grouped by UI intent (e.g. offers, category items)

Provides a nextPageToken for cursor-based pagination

Includes category metadata and filter definitions

Important Notes

This endpoint does not return full product data

Pagination is token-based, not page-number-based

Designed for frontend scalability, which makes it ideal for scraping

2. Product Hydration (PUT)

Endpoint

/api/webproductpagews/v6/products

Purpose

Accepts a list of product UUIDs

Returns fully “decorated” product objects

Data Returned

Product name, brand, size

Pricing and unit pricing

Promotions and availability

Images and category paths

Flags (e.g. vegetarian, alcohol, frozen)

This endpoint provides everything required to build a complete product dataset.

Architectural Outcome

By chaining these two endpoints:

Category → Product IDs → Product Details

we can:

Eliminate JavaScript rendering entirely

Remove Playwright from the stack

Avoid brittle DOM selectors

Achieve deterministic, high-throughput crawling

This mirrors the exact data contract used by the production frontend.

Why Scrapy-Only Is Sufficient

No authentication required

No cookies or session state needed

Stable JSON schemas

Cursor pagination supports large catalogues

Batched hydration reduces request volume

This makes Scrapy the optimal tool for this problem.

Performance Expectations

With:

~300 product IDs per page

Batched hydration requests (20–50 IDs per call)

Token-based pagination

The pipeline can realistically extract 10,000+ products in minutes, with low memory overhead and minimal CPU usage.

Next Steps

Planned improvements and extensions:

Category Spider

Extract all categories and product counts

Persist category metadata

ID Pagination Spider

Walk each category using nextPageToken

Deduplicate product UUIDs across categories

Product Hydration Spider

Batch UUIDs efficiently

Handle retries and partial failures

Data Layer

Normalize product fields

Store raw JSON alongside cleaned outputs

Optional database integration

Framework Expansion

Abstract common logic

Extend to additional UK retailers with similar architectures

Project Intent

This project is designed as:

A data engineering / web data portfolio piece

A demonstration of API reverse-engineering

An example of replacing browser automation with scalable backend integration