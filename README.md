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

## 🛰️ How a message moves through ECHO

<p align="center">
  <img src="art/message-path.svg" width="880" alt="Animated diagram: a message from the ECHO Android app goes into WebSocket hub instance 1, through Redis pub/sub to instance 2 and out to another user, and is saved to MongoDB with a per-chat sequence number">
</p>

**[ECHO](https://github.com/shoonya0/ECHO)** is my real-time chat backend in Go. Each server runs its own WebSocket hub and Redis pub/sub joins them, so a user on one instance can talk to a user on another. Every message is saved in a MongoDB transaction with a gap-free per-chat `seq` so the order never breaks. JWT on every route with a `jti` blacklist in Redis, and admin / member roles inside each chat.

## 🔁 Tap pay twice, get charged once

<p align="center">
  <img src="art/idempotency.svg" width="880" alt="Animated sequence diagram: the first Pay request takes a Redis lock, charges the gateway and caches the 2xx response; the retry with the same idempotency key gets the cached response and the gateway is not called again">
</p>

I was the only backend engineer on a UPI payments app before launch (private repo). I wrote the LLD and the 5-table core PostgreSQL schema and built a Go modular monolith with Asynq workers. The diagram is the retry path: an idempotency key with a Redis lock, a state machine for transaction status and webhook reconciliation that is safe to run twice. Covered by 40 test files.

## 📈 14k sockets on one desktop

<p align="center">
  <img src="art/load-test.svg" width="880" alt="Terminal output of the ECHO load test: 14,000 concurrent WebSockets held with 0 failed and 0 lost messages, p50 about 12 ms, p95 16 to 50 ms, and go test -race passing with 315 tests">
</p>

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

## 🚀 Projects

| Project | What it is | Stack |
| :-- | :-- | :-- |
| **[ECHO](https://github.com/shoonya0/ECHO)** | Real-time chat backend. WebSocket hubs joined by Redis pub/sub. 315 tests | `Go` `Gin` `Redis` `MongoDB` |
| **[ECHO-app](https://github.com/shoonya0/ECHO-app)** 📱 | The Android client for ECHO. Twelve screens with one socket per client, cursor paging for history and tokens in an encrypted store. 100+ unit tests | `Kotlin` `Compose` `Hilt` `Retrofit` |
| **[Go-Game](https://github.com/shoonya0/Go-Game)** | 8-level platformer in Go from one codebase to native and WebAssembly. v1.0 with 220+ tests and CI. [Play it](https://go-game-dfjz.onrender.com) | `Go` `Ebitengine` `WASM` `Docker` |
| **[wisper](https://github.com/shoonya0/wisper)** | Offline speech to text on my own AMD GPU with whisper.cpp and Vulkan. No cloud | `Python` `whisper.cpp` `Vulkan` |

I build the Android side too, mainly so I can test my own backends from a real client. Both phones in the ECHO diagram above run ECHO-app.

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

## 📊 GitHub activity

<p align="center">
  <img height="165" src="https://github-readme-stats.shion.dev/api?username=shoonya0&theme=github_dark&hide_border=true&show_icons=true&include_all_commits=false&count_private=false" alt="GitHub stats">
  <img height="165" src="https://github-readme-stats.shion.dev/api/top-langs/?username=shoonya0&theme=github_dark&hide_border=true&layout=compact" alt="Top languages">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/shoonya0/shoonya0/output/snake-dark.svg">
    <img src="https://raw.githubusercontent.com/shoonya0/shoonya0/output/snake.svg" alt="Snake eating my contribution graph" width="880">
  </picture>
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
