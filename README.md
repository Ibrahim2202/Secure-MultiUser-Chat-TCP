# Secure Multi-User Chat — TCP Socket Communication System

A multi-threaded TCP server-client system in Python enabling real-time, concurrent messaging between multiple clients and a central host.

## Overview

Built to explore low-level network programming: how multiple clients can connect to a single server simultaneously, exchange messages in real time, and have their connections managed reliably without blocking one another.

## Approach

- **Server:** A central TCP server that accepts multiple simultaneous client connections, each handled on its own thread.
- **Concurrency:** Multi-threading is used so the server can process messages from many clients at once without one client's activity blocking another's.
- **Reliability:** Includes connection management and error handling to gracefully deal with client disconnects and transmission issues over TCP/IP.

## Tech Stack

Python · Socket API · Multi-threading · TCP/IP

## Status

Functional client-server prototype demonstrating core socket programming and concurrency concepts.
