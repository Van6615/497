# Senior Capstone Proposal (One-Page Version)

## Project Title
*AI-Powered Personal Styling Advisor*

---

## Team Members
- Harry Wan (Project Manager/Algorithm, wanh9744@uwec.edu)
- Yiheng Wang (Back-end, wangy6899@uwec.edu)
- Haofu Jiang (Database, jiangh9942@uwec.edu)
- Peirui Tang (Front-end, tangp8578@uwec.edu)

---


## 1. Problem Statement
*In today's fast-paced world, many people face the daily dilemma of “what to wear today.” While the internet offers a wealth of fashion information, there remains a lack of an intelligent recommendation platform that can integrate different occasions, weather conditions, personal style, and shopping channels to help users quickly make stylish, well-fitting outfit decisions that can be purchased directly.*

---

## 2. Objectives
- Goal 1  Build a personalized outfit advisor system that integrates user profiles, environmental data, and product catalogs.
- Goal 2  Provide real-time outfit recommendations tailored to style, occasion, climate, and personal preferences.
- Goal 3  Offer an intuitive interface with optional purchase links to enhance user experience and practicality.

---

## 3. Proposed Approach
*We will adopt a frontend-backend separation architecture. The frontend will utilize the React framework to build dynamic, responsive user interfaces. The backend will employ Python and its Flask framework to handle business logic, leveraging its robust library support for analyzing fundamental image characteristics (such as dominant color tones) and implementing core recommendation algorithms. MySQL will serve as the database to store user information, individual garment data, and style tags. Real-time weather data will be obtained by calling free public Weather APIs.*

---

## 4. Expected Deliverables
*A fully functional, online-accessible web application prototype.

Complete project source code hosted in the team's GitHub repository.

Detailed project development documentation and a final summary report.

Presentation slides for the final presentation (Poster/Slides).*

---

## 5. Timeline
| Week(s) | Task |
|---------|------|
| 1–3     | Requirement analysis, system design, determining the technology stack, and setting up the project framework |
| 4–7     | Core Feature Development (User Profile Module, Backend Recommendation Logic, Intelligent Algorithms) |
| 8–10    | Front-end and back-end integration, API integration, system testing, and feature optimization |
| 11–12   | Final report & presentation |

---

## 6. Resources Needed
*Development Environment: VS Code, GitHub

Technology Stack: React, Python (Flask/Django), MySQL

External APIs: Weather APIs (e.g., OpenWeatherMap)

Data: Small fashion product catalog (images, attributes, purchase links)*

---

## 7. Potential Challenges
*Insufficient data integrity: Limited initial product database size → Utilize a small local database, with scalability for future expansion.

User privacy: Involves photo uploads → Provide an option to “Skip uploading, enter data only.”

Time constraints: Excessive features may cause timeouts → Prioritize core functionality (input–recommendation–display), with other features as optional extensions.

Accuracy of Recommendation Algorithms: Outfit recommendations are highly subjective, and early algorithms may not fully satisfy all users' aesthetic preferences.*

---

## 8. Impact
*This project is not merely a technical exercise but an innovative application closely integrated into daily life. It applies artificial intelligence technology to the fashion industry, aiming to simplify everyday decision-making and boost personal confidence. Through this platform, users can manage their wardrobes more efficiently, discover new outfit inspirations, and ultimately transform technology into a practical tool that enhances their quality of life.*
