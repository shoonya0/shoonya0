<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/card-dark.svg">
    <img src="assets/card-light.svg" alt="Terminal card with an ASCII portrait of Krishan Singh and his stack, projects and ratings" width="880">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/shoonya0">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=18&duration=3200&pause=900&color=3FB950&center=true&vCenter=true&width=720&lines=Backend+developer+%C2%B7+Go+%2F+Redis+%2F+PostgreSQL+%2F+MongoDB;Idempotent+payments+and+retry-safe+APIs;14k+concurrent+WebSockets+in+a+local+load+test;Codeforces+Expert+(max+1609)" alt="Backend developer. Go / Redis / PostgreSQL / MongoDB. Idempotent payments and retry-safe APIs. 14k concurrent WebSockets in a local load test. Codeforces Expert (max 1609).">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Open_to-SDE--1_Backend-3fb950?style=flat-square" alt="Open to SDE-1 Backend">
  <img src="https://img.shields.io/badge/Joining-Immediately-3fb950?style=flat-square" alt="Can join immediately">
  <img src="https://img.shields.io/badge/Primary-Go-00ADD8?style=flat-square&logo=go&logoColor=white" alt="Primary language Go">
  <img src="https://img.shields.io/badge/Codeforces-Expert_(max_1609)-1F8ACB?style=flat-square&logo=codeforces&logoColor=white" alt="Codeforces Expert (max 1609)">
</p>

I am a backend developer and I write mostly Go. I have built chat and payment backends where my main focus was on the parts that fail quietly: a payment that goes through twice when the user hits retry and a socket that drops in the middle of a message. So most of my time goes on idempotency keys / state machines / Redis locks and tests that hold under `-race`.

## ⚙️ How I build backends

| Problem | What I do about it |
| :-- | :-- |
| A client retries a payment | `X-Idempotency-Key` middleware with a Redis `SETNX` lock and only 2xx responses cached |
| Status changes come in out of order | A pure state machine for transaction status and idempotent webhook reconciliation |
| A gateway goes down | HMAC-signed calls behind a circuit breaker (opens after 5 failures, half-open lets 1 through) |
| Someone hammers the API | Sliding-window rate limit on Redis ZSET + Lua |
| A stolen token | Device-bound JWT access and refresh tokens with rotation, `jti` blacklist in Redis |
| Messages must arrive in order | Gap-free per-chat `seq` with MongoDB transactions |
| More than one server | One WebSocket hub per instance with Redis pub/sub fan-out so every instance sees the same rooms |

## 🚀 Selected work

### [ECHO](https://github.com/shoonya0/ECHO): real-time chat backend

`Go` `Gin` `WebSocket` `Redis` `MongoDB` `JWT` `Docker`

- Load tested on one desktop to **14,000 concurrent WebSocket connections** with zero failed connections and **zero lost messages** (p50 about 12 ms, p95 in the 16–50 ms range).
- **315 tests**, and `go test -race ./...` runs clean.
- JWT auth on every route with Redis token revocation, and admin / member roles inside each chat.
- Deployed on Render. The 14k number is from the local load test, not from the Render instance.

```mermaid
flowchart LR
    A["📱 ECHO-app<br/>Kotlin / Compose"] -- "REST + WebSocket" --> LB{{"Gin API"}}
    LB --> H1["WS hub<br/>instance 1"]
    LB --> H2["WS hub<br/>instance 2"]
    H1 <-- "pub/sub fan-out" --> R[("Redis<br/>pub/sub · jti blacklist")]
    H2 <-- "pub/sub fan-out" --> R
    H1 --> M[("MongoDB<br/>transactions · per-chat seq")]
    H2 --> M
```

### UPI payments backend (private, pre-launch)

`Go` `Gin` `PostgreSQL` `Redis` `Asynq`

I was the only backend engineer on a UPI payments app before launch. I wrote the LLD and the 5-table core PostgreSQL schema, and built a Go modular monolith with Asynq workers. The idempotency, state machine, circuit breaker and token work in the table above comes from here. It is covered by 40 test files. The code is private.

### [Go-Game](https://github.com/shoonya0/Go-Game): 2D platformer in Go

`Go` `Ebitengine` `WebAssembly` `Docker` `GitHub Actions`

8 levels from one codebase that builds for native and WebAssembly, with quadtree collisions and a save system. Shipped v1.0 with **220+ unit tests** and CI (vet, lint, native + WASM builds). [Play it live](https://go-game-dfjz.onrender.com).

## 📱 Android side

### [ECHO-app](https://github.com/shoonya0/ECHO-app): Android client for ECHO

`Kotlin` `Jetpack Compose` `Hilt` `Coroutines / Flow` `Retrofit` `OkHttp`

Twelve screens with one socket per client and cursor paging for chat history. Tokens are kept in an encrypted store. It has 100+ unit tests and instrumented tests. I built it so I could test my own backend from the client side.

<details>
<summary><b>More things I have built</b></summary>
<br>

| Project | What it is | Stack |
| :-- | :-- | :-- |
| **[wisper](https://github.com/shoonya0/wisper)** | Offline speech to text on my own AMD GPU with whisper.cpp and Vulkan. No cloud | `Python` `whisper.cpp` `Vulkan` |
| Go audio engine (internship) | Removed background noise from live streams with GStreamer and FFT-based speech detection | `Go` `GStreamer` |

</details>

## 💻 Tech stack

**Backend**<br>
<img src="https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white" alt="Go">
<img src="https://img.shields.io/badge/Gin-008ECF?style=for-the-badge&logo=gin&logoColor=white" alt="Gin">
<img src="https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white" alt="Java">
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/C++-00599C?style=for-the-badge&logo=c%2B%2B&logoColor=white" alt="C++">

**Data**<br>
<img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
<img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis">
<img src="https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB">
<img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">

**Android**<br>
<img src="https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white" alt="Kotlin">
<img src="https://img.shields.io/badge/Jetpack_Compose-4285F4?style=for-the-badge&logo=jetpackcompose&logoColor=white" alt="Jetpack Compose">
<img src="https://img.shields.io/badge/Android-34A853?style=for-the-badge&logo=android&logoColor=white" alt="Android">

**Tooling**<br>
<img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
<img src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions">
<img src="https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white" alt="Postman">
<img src="https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Linux">
<img src="https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black" alt="Render">

## 🏆 Competitive programming

[Codeforces](https://codeforces.com/profile/_Shoonya_) **Expert (max 1609)** · [CodeChef](https://www.codechef.com/users/krish200599) **4★** with 500+ solved · [LeetCode](https://leetcode.com/u/krish200599) **400+** solved

A shortest path question in a contest and a retry path in a payments service are the same kind of problem.

## 📊 GitHub stats

<p align="center">
  <img height="165" src="https://github-readme-stats.shion.dev/api?username=shoonya0&theme=github_dark&hide_border=true&show_icons=true&include_all_commits=false&count_private=false" alt="GitHub stats">
  <img height="165" src="https://github-readme-stats.shion.dev/api/top-langs/?username=shoonya0&theme=github_dark&hide_border=true&layout=compact" alt="Top languages">
</p>

## 📫 Reach me

<p>
  <a href="mailto:krish200599@gmail.com"><img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
  <a href="https://www.linkedin.com/in/krishan-s-9016a0220"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://codeforces.com/profile/_Shoonya_"><img src="https://img.shields.io/badge/Codeforces-1F8ACB?style=for-the-badge&logo=codeforces&logoColor=white" alt="Codeforces"></a>
  <a href="https://leetcode.com/u/krish200599"><img src="https://img.shields.io/badge/LeetCode-FFA116?style=for-the-badge&logo=leetcode&logoColor=black" alt="LeetCode"></a>
</p>

If you are hiring for a backend SDE-1 role (Go first) I would like to hear about it. I can join immediately.

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=shoonya0&icon=0&color=3fb950&style=flat-square" alt="Profile views">
</p>
