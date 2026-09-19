# Answers to the Questions of Understanding (data collection)

**Rule used in this file.** Every answer is built from verbatim quotes of the sources ("…"),
followed by the source tag and page. Connecting words of my own are limited to labels such as
"Fischer:". Anything that is my own arithmetic is marked **[own estimate, not from a source]**.
Anything the sources do not answer is marked **MISSING INFORMATION NEEDED** or "not reported"
together with the pages that were checked.

**Source tags**

| Tag | Source (local file) |
|---|---|
| Fischer 2021 | D. Fischer, S. von Goeldel, G. Jacobs, A. Stratmann, *Numerical investigation of effects on replenishment in rolling point contacts using CFD simulations*, Tribol. Int. 157 (2021) 106858 (`Fischer_Dennis.pdf`) |
| Fischer 2023 | D. Fischer, *Einflüsse durch Grundöl und Verdicker auf den Schmierfilmaufbau in fettgeschmierten Wälzkontakten*, Diss. RWTH Aachen 2023. Printed page numbers from the German PDF. "Engl." = the English translation in the project folder (`Influences of base oil and thickener….docx`); obvious machine-translation slips are corrected in [brackets] |
| Fischer 2018 | D. Fischer, G. Jacobs, A. Stratmann, G. Burghardt, *Effect of Base Oil Type in Grease Composition on the Lubricating Film Formation in EHD Contacts*, Lubricants 6 (2018) 32 |
| Zhang 2023 | S. Zhang, G. Jacobs, S. Vafaei, S. von Goeldel, F. König, *CFD investigation of starvation behaviors in a grease lubricated EHL rolling contact*, Forsch. Ingenieurwes. (2023), doi:10.1007/s10010-023-00633-2 |
| Zhang 2024 | S. Zhang, Dissertation RWTH Aachen, 2024 (`Zhang_Dissertation_20240826.pdf`); printed page numbers |
| Nogi 2015 | T. Nogi, *An Analysis of Starved EHL Point Contacts with Reflow*, Tribol. Online 10 (2015) 64–75 |
| Cann 2004 | P.M.E. Cann, B. Damiens, A.A. Lubrecht, *The transition between fully flooded and starved regimes in EHL*, Tribol. Int. 37 (2004) 859–864 |
| Cen 2020 | H. Cen, P.M. Lugt, *Replenishment of the EHL contacts in a grease lubricated ball bearing*, Tribol. Int. 146 (2020) 106064 (only the abstract and highlights are in the folder) |
| Chen 2022a | H. Chen, W. Wang, Z. Zhao, H. Liang, *Evolution and flow maps of the oil layer in successive rolling point contact systems: Bearing as a case*, Phys. Fluids 34 (2022) 032110 |
| Chen 2023 | H. Chen, H. Liang, W. Wang, S. Zhang, *Investigation on the oil transfer behaviors and the air–oil interfacial flow patterns in a ball bearing under different capillary conditions*, Friction 11 (2023) 228–245 |
| Chen 2022b | H. Chen, W. Wang, H. Liang, X. Ge, *Observation of the oil flow in a ball bearing with a novel experiment method and simulation*, Tribol. Int. 174 (2022) 107731 |
| Chen 2024 | H. Chen, W. Wang, X. Ge, H. Liang, *A quantitative experimental study of oil transport around a rolling point contact zone using pixel-dependent fluorescence method*, Tribol. Int. 200 (2024) 110138 |
| Gao 2022 | M. Gao, H. Liang, W. Wang, H. Chen, *Oil redistribution and replenishment on stationary bearing inner raceway*, Tribol. Int. 165 (2022) 107315 |
| Chan 2007 | R.T.P. Chan, R.F. Martinez-Botas, R. Gohar, *Isoviscous flow past a rigid sphere partially immersed in a thin oil film* (Wiley, 2007) |
| Shetty 2024 | P. Shetty, *On the film thickness in grease lubricated deep groove ball bearings*, PhD thesis, Univ. Twente 2024 |
| Sadeghi 2024 | F. Sadeghi, U. Arya, S. Aamer et al., *A Review of CFD Approaches Used to Investigate Lubrication of Rolling Element Bearings*, J. Tribol. 146 (2024) 100801 |
| Zhao 2025 | R. Zhao, P. Zhou, J. Zhong, D. Yang, J. Ling, *A Comparative Investigation of CFD Approaches for Oil–Air Two-Phase Flow in High-Speed Lubricated Rolling Bearings*, Machines 13 (2025) 678 |
| STT | Schaeffler, *Technical Pocket Guide* (STT); printed page numbers |
| LL-deck | M. Plogmann, B. Jakob, P. Roedel, K. Juckelandt, *Rolling bearing friction and film thickness for greased bearings – measurements and simulation*, Leeds–Lyon talk, Sept. 2026 (Schaeffler internal); slide numbers |
| CR-deck | Schaeffler, *Concept Request – Evaluation of the influence of bearing size and contact type on starvation* (`01_plan_CFD_2.pptx`), 21.05.2026; slide numbers |
| OD-deck | M. Plogmann, *Oil distribution CFD* (`Suche_Student/…ConceptRequest….pptx`), 21.05.2026 |

---

## 1. EHL contact: pressure build-up, necessary conditions, film-thickness parameters

### 1.1 How does the pressure build-up work in an EHL contact?

- Fischer 2023 (§3.1, printed p. 4, Engl.): "Lubricant that adheres to the surfaces is conveyed into contact by their movement u1 and u2. The gap narrowing builds up hydrodynamic pressure, which increases with increasing gap narrowing. Due to the pressure-dependent viscosity of lubricating oils, the lubricant solidifies at high pressure so that it is not completely displaced from contact. This allows the surfaces to be separated by a lubricating film in tribological contact. The contact pressure depends on geometry, material and the external force. The pressure counteracts the external force via the contact surface, so that a balance of forces is established at the stationary operating point. In this process, the elastic contact partners deform according to the EHD theory […]. In the middle area of the contact, the central lubricating film thickness hc is established and the surfaces run almost parallel to each other. At the exit of the contact, the elastically deformed material of the contact partners springs back, so that a characteristic constriction with a minimum lubricating film thickness is formed. Before the cross-sectional narrowing, the fluid accumulates, so that the pressure rises again and a pressure peak can occur."
- Fischer 2023 (§3.2.4, Engl.): "The hydrodynamic pressure in the fluid can only build up from the meniscus onwards, where the oil films of the two surfaces meet and completely fill the gap between the contact partners with oil [BON83]."
- Zhang 2024 (p. 47): "For a fully flooded condition […], there is sufficient oil present in front of the contact. Hence, the meniscus is absent in the simulation domain. The pressure build-up starts relatively far upstream of the contact and has a near-zero pressure gradient. Therefore, the typical pressure distribution of an EHL point contact, with the maximum pressure at the contact center, can be observed. In contrast, the starved pressure build-up can only begin after the meniscus, which is closer to the Hertzian contact with a non-zero pressure gradient."

### 1.2 What is necessary for the pressure build-up?

Taken from the quotes in 1.1 (Fischer 2023, §3.1 and §3.2.4):
1. "Lubricant that adheres to the surfaces" and surface motion: it "is conveyed into contact by their movement u1 and u2".
2. A converging gap: "The gap narrowing builds up hydrodynamic pressure".
3. "pressure-dependent viscosity": "the lubricant solidifies at high pressure so that it is not completely displaced from contact".
4. A gap completely filled with oil: pressure builds "only […] from the meniscus onwards, where the oil films of the two surfaces meet and completely fill the gap".
5. Elastic deformation and a force balance: "The pressure counteracts the external force via the contact surface".

### 1.3 Which parameters are relevant for the film thickness?

- Fischer 2023 (§3.1, Engl.): "Lubricating film thickness, deformation and pressure profile in the EHD contact are essentially dependent on operating, material and lubricant properties, such as pressing [load], rolling speed, temperature, modulus of elasticity and viscosity."
- Fischer 2023 (p. 19, Eqs. 3.6–3.9), after Hamrock and Dowson:
  h_c,ff = 2.69 · U^0.67 · G^0.53 · W^−0.067 · (1 − 0.61 e^−0.73k) · R_x
  h_min,ff = 3.63 · U^0.68 · G^0.49 · W^−0.073 · (1 − e^−0.68k) · R_x
  with U = η0·u_Roll/(E_red·R_x), G = E_red·α_p, W = F/(E_red·R_x²), 1/E_red = ½[(1−ν1²)/E1 + (1−ν2²)/E2] and k = 1.03·(R_y/R_x)^0.64.
  "η0 describes the dynamic viscosity at ambient pressure, uRoll […] the average velocity between the surface velocities […], E1 and E2 the modulus of elasticity, and ν1 and ν2 the transverse contraction numbers of the contact partners, Rx and Ry the radii of curvature in the roll and width directions […], F the applied load and αp the pressure-viscosity coefficient." (Engl.)
- Fischer 2023 (Engl.): "for an accurate calculation of the lubricating film thickness, the determination of the pressure-viscosity coefficient at 2000 bar αp,2000 from measurements on the high-pressure viscometer is decisive [HEN13]."
- Fischer 2023 (§3.1, Engl.), on why film thickness matters: "The lubrication condition is determined by the specific lubricating film thickness λ, which relates the lubricating film thickness in contact h (hc or hmin) to the sum roughness […]. In EHD contacts, a complete separation of the surfaces is achieved in the area of full lubrication or fluid friction at a specific lubrication film thickness λ ≥ 3."

### 1.4 How strong is which influence (speed, viscosity, load)?

- Nogi 2015 (p. 69): "the central film thickness is proportional to the rolling speed to the power of 0.67 and the load to the power of −0.067 according to the fully flooded H-D formula [2]".
- From Eqs. 3.6 and 3.8 (Fischer 2023, p. 19): viscosity η0 and speed u_Roll enter only through U, so h_c,ff ∝ (η0·u)^0.67. Load enters through W^−0.067. The pressure-viscosity coefficient enters through G^0.53.
- Under starvation the ranking changes. Cann 2004 (Abstract): the transition is controlled by "four primary factors controlling lubrication level; these are volume of oil, contact dimensions, oil viscosity and speed." Cann 2004 (p. 859): "The fully flooded regime is characterized by a film thickness, which increases with increasing speed, in accordance with the Hamrock–Dowson rules [4]. In the starved regime, the opposite is true and the film decreases with increasing speed [5]."
- Cen 2020 (Abstract): "for sealed-for-life bearings, starvation already occurs at relatively low speeds, where the film thickness could be described by the product of speed, viscosity and Hertzian semi-contact width. […] The film thickness decreases as a function of speed and viscosity, but the effect is only small leading to an almost constant film thickness with increasing product of viscosity and speed."
- Shetty 2024 (Summary, p. IX): "the film thickness in a grease lubricated bearing initially increases with speed, similar to oil-lubricated contacts. With further increase in speed, the film thickness becomes almost constant; no further increase due to starvation. It also does not decrease with increasing speed due to a balancing replenishment mechanism."

---

## 2. Bearing types and their contact situation (Schaeffler Technical Pocket Guide only)

STT (printed p. 569, "Overview of common rolling bearings", diagram "Rolling bearings for rotary motion"):

| Load group (STT) | Ball bearings (STT) | Roller bearings (STT) |
|---|---|---|
| Predominantly radial loads | Deep groove ball bearings; Aligning deep groove ball bearings; Self-aligning ball bearings; Magneto bearings; Angular contact ball bearings; Ball bearing track rollers | Cylindrical roller bearings with cage; Cylindrical roller bearings, full complement; Spherical roller bearings; Barrel roller bearings; Toroidal roller bearings; Needle roller bearings; Needle roller and cage assemblies; Drawn cup needle roller bearings; Yoke and stud type track rollers |
| Combined radial and axial loads | Magneto bearings (in pairs); Angular contact ball bearings, single row; Angular contact ball bearings, double row; Four point contact bearings; Ball bearing slewing rings | Tapered roller bearings (in pairs); Cylindrical roller bearings with ribs; Crossed roller bearings; Roller bearing slewing rings; Combined radial/axial bearings |
| Exclusively axial loads | Axial deep groove ball bearings; Axial angular contact ball bearings | Axial cylindrical roller bearings; Axial spherical roller bearings; Axial needle roller bearings |

**Contact situation, in the words of STT**

- Contact types (STT p. 263–264, "Hertzian contact and pressure"): "Point contact ball/ball", "Point contact ball/plane", "Line contact": "Cylinder/cylinder", "Cylinder/plane". For point contact: "Main axes of the 'elliptical' contact area a, b; a = major semi-axis; b = minor semi-axis". For line contact: "Contact area = rectangle".
- Rolling elements (STT p. 650): "Rolling elements are the connecting elements and contact elements between the stationary and the moving part of the rolling bearing. As the basis of the rolling element type, they essentially determine the characteristics of the bearing." Table: Ball → Ball bearing; Cylindrical roller → Cylindrical roller bearing; Needle roller → Needle roller bearing …; Tapered roller → Tapered roller bearing.
- Roller vs ball (STT p. 586): "Due to the line contact between the rolling elements and raceways, it [rigidity] is higher in roller bearings than in ball bearings." Needle bearings (STT p. 665): "Due to the line contact, they are particularly suitable for bearing arrangements with high radial load carrying capacity and rigidity in a restricted radial design envelope."
- Deep groove ball bearing (STT p. 651): "Due to their very low frictional torque, deep groove ball bearings are suitable for high and very high speeds. […] Due to the raceway geometry and the balls, the bearings can support axial loads in both directions as well as radial loads."
- Groove conformity of a deep groove ball bearing (STT p. 268, "Hertzian pressure in rolling bearings"): "ball – outer ring r_a ≈ 0,53 · D_w"; "ball – inner ring r_i ≈ 0,52 · D_w".
- **Self-aligning ("pendulum", *Pendelkugellager*) ball bearing** (STT p. 655): "In the self-aligning ball bearing, two rows of rolling elements are held in two raceway grooves on the inner ring […]. The raceway on the outer ring has a curved form. The cage combines the two rows of balls and the inner ring to form a unit that can align itself by swivelling relative to the outer ring." STT p. 268: "Self-aligning ball bearings, ball – outer ring: r_a = (d_M + D_w)/2", "cos τ = 0".
- Static load limit (STT p. 584): the basic static load rating C0 is reached when the Hertzian pressure is "for roller bearings, 4000 N/mm²; for ball bearings, 4200 N/mm²; for self-aligning ball bearings, 4600 N/mm²".
- Angular contact ball bearings (STT p. 653): "the forces are transmitted from one raceway to the other at a specific contact angle […]. The contact angle is normally 15°, 25°, 30° or 40°." Four point contact bearings (STT p. 655): "Due to the large contact angle (usually 35°), four point contact bearings are suitable for high axial forces in alternating directions."
- Barrel, spherical and toroidal roller bearings (STT p. 663–664): "Barrel roller bearings have a concave outer ring raceway in the same way as self-aligning ball bearings and spherical roller bearings." "Spherical roller bearings have a very high radial load carrying capacity".

*User note (not an STT statement):* according to the supervisor, the pendulum (self-aligning) type is the only ball bearing that comes close to a roller bearing in load-carrying capacity and contact. STT supports part of this: it groups the self-aligning ball bearing with the barrel and spherical roller bearings by their concave outer raceway (p. 663), and it gives the self-aligning ball bearing the highest C0 Hertzian pressure limit (4600 N/mm², p. 584).

---

## 3. Starvation

### 3.1 What does starvation mean?

- Fischer 2021 (p. 1): "At high rolling speeds, the amount of displaced lubricant is higher than the amount, which is replenished. This lubricant depletion leads to a film thickness decrease, which is referred to as starvation [14,15]. In this range, mixed lubrication is likely to occur, which induces premature bearing failures due to high friction and wear."
- Zhang 2023 (p. 1–2): "when the amount of oil supplied to the contact inlet is insufficient, the EHL film thickness decreases, having the risk of metal to metal contact. This lubrication condition is referred to as starvation [27]."
- Fischer 2023 (§3.2.3, Engl.): "If the lubricating film thickness of grease falls below that of the corresponding base oil with an unlimited amount of oil, the occurrence of starvation is defined according to [WIL79] at this rolling speed".
- LL-deck (slide 10): "Starvation is caused by limited amount of oil and therefore distance of the meniscus to the Hertzian contact xmin."

### 3.2 We have a limited meniscus distance: how do the authors describe starvation and its levels?

| Author | Measure of starvation | Levels, in the author's words |
|---|---|---|
| Hamrock & Dowson (via Fischer 2023, p. 21–22) | meniscus distance m vs critical m* | h_c,s = h_c,ff for m > m*; h_c,s = h_c,ff · ((m − a)/(m* − a))^0.29 for m ≤ m* (Eq. 3.14), with m* = [1 + 3.06 (h_c,ff·R_x/a²)^0.58]·a (Eq. 3.13) |
| Fischer 2023 (p. 17, Fig. 3.10) | m relative to m* and a | "Unbegrenzte Ölmenge m > m*"; "Mildes Starvation m ≤ m*, m > a"; "Schweres Starvation m ≤ m*, m = a". Engl.: "If the meniscus distance approaches the EHD contact, severe starvation occurs […]. If the distance […] reaches the edge of contact, and is thus equal to the HERTZ semi-axis in the x-direction a, then a constant level, the so-called limit lubrication film thickness hlim" is reached |
| Fischer 2021 (p. 5–6) | flow state I / II, index FS | "In state I, the lubricant flow forms an enclosed shape […] a sufficient lubricant supply for a fully flooded film formation is ensured." State II: "butterfly shape, which forms two separated oil bands and a concave inlet boundary". FS = Ca^2.1·cos(θ): "State I FS < 0.0058; Transition FS_trans. = 0.0058; State II FS > 0.0058" (Eq. 11) |
| Cann 2004 (p. 863) | Starvation Degree SD = η0·u·a/(h_oil·σ) | "So that for SD < 1.5 hc/hcff = 1, for SD > 1.5 hc/hcff = (1.5/SD)^1.67." |
| Zhang 2024 (p. 52–53) | meniscus shape and the starved zone | mild: "concave oil/air meniscus", "the lubrication condition at the contact sides remains fully flooded"; severe: "the meniscus approaches the Hertzian radius […] and a convex meniscus appears in front of the contact […]. Therefore, severe starvation occurs, and the starved zone expands to the sides" |
| Nogi 2015 (p. 64) | inlet distance from side bands | "At higher capillary numbers, the side bands move away from the center of the track and the inlet distance decreases. This is a main cause of starvation in EHL point contacts." |
| Chen 2024 (Abstract) | replenishment ratio RR | "the replenishment ratio (RR) is closely related with capillary number (Ca) values as a negative exponential relationship" |
| LL-deck (slides 13–18) | relative meniscus distance x_min | "xmin = −10" (reference) vs "xmin = −1.2 (strong starvation)" |

---

## 4. The meniscus

### 4.1 What is a meniscus?
- Fischer 2021 (p. 2): "The flow shape changes to a butterfly shape, which forms two separated oil bands and a concave inlet boundary between oil and ambient air, known as inlet meniscus."
- Fischer 2023 (§3.2.4, Engl.): "Before contact, the phase boundary between oil and air is marked by a concave lubricant meniscus."
- Fischer 2021 (p. 4), on how m is measured in CFD: "The meniscus distance is determined by measurement within the third cycle for all cells close to the contact, which contain at least 99% oil".

### 4.2 What is influenced by the meniscus?
- Pressure: Fischer 2023 (§3.2.4, Engl.): "the pressure build-up begins with a pressure gradient non-zero [WIJ98] at a limited amount of oil due to the discontinuity at the phase boundary. If the meniscus distance decreases, the pressure gradient increases and the lubricating film thickness decreases [TIP68]. The pressure curve and the deformation of the contact partners approximate the course according to HERTZ for dry contacts".
- Film thickness: Fischer 2021 (p. 2): "If the meniscus approaches the EHD-contact and the distance drops below a critical value, the film thickness decreases due to starvation".
- Friction: LL-deck (slide 15): "Rolling friction is strongly reduced due to starvation." (slide 17): "Reasons for strong friction reduction: some areas do not contribute to rolling friction any more; the pressure distribution gets symmetrical + parallel gap → small integral value according to Crook formula".
- Surface deformation and fatigue: Zhang 2023 (p. 8): "with an increasing speed, the maximum deformation and the waviness of the pressure profile increases, thereby inducing a so-called cutting effect, which may lead to fatigue-critical stress conditions at the contact center."

### 4.3 What can we take from the Leeds–Lyon presentation? (film thickness and friction vs speed and meniscus distance)
- LL-deck (slide 18), Telos EHL simulations, "EHL-simulations show: Film thickness and friction change with meniscus distance. Stronger reduction in rolling friction than in film thickness. Change of film thickness only for small relative meniscus distance".
- Values read from the plot on slide 18 (approximate; read by eye from the figure):

| Speed | h_c at x_min = −10 (µm) | h_c at x_min ≈ −1 (µm) | rolling resistance at x_min = −10 (N) | at x_min ≈ −1 (N) |
|---|---|---|---|---|
| 1 m/s | ≈ 0.34 | ≈ 0.12 | ≈ 0.17 | ≈ 0.03 |
| 4 m/s | ≈ 0.94 | ≈ 0.15 | ≈ 0.47 | ≈ 0.03 |
| 7 m/s | ≈ 1.40 | ≈ 0.15 | ≈ 0.70 | ≈ 0.03 |
| 10 m/s | ≈ 1.79 | ≈ 0.15 | ≈ 0.80 | ≈ 0.03 |

  The film curves stay almost flat down to x_min ≈ −3 and fall steeply only below x_min ≈ −2. The friction curves (dashed) fall already from x_min ≈ −5.
- LL-deck (slide 12): "A curved meniscus can be taken into account and the results fit well to the film thickness determined in optical film measurements (ball-on-disc). The next results are derived with straight meniscus."
- LL-deck (slide 19): load cases L1–L5, 270–3770 N, Hertzian pressure 1206–2904 MPa, rolling velocity 1.35–17.5 m/s: "Approximation fits well to the simulated rolling friction reduction by starvation".
- LL-deck (slides 21–22), 6207 DGBB, "200N axial load", "Speed = 7000rpm", "Oil = ISO VG 46, 500µl oil volume": "Reduction of friction over time visible, reason = starvation by oil distribution within the bearing"; "Small oil amounts lead to starvation from the start"; "At the end of the test less than 5 of 500µl oil remain at the contacts". Torque goes from "M = 9.5Ncm = 100%" to "M = 1.5Ncm = 16%".
- LL-deck (slide 26, conclusions): "Starvation occurs with limited amount of lubricant. Starvation is time-dependent! Influence of starvation on friction can be simulated!"

### 4.4 Why is the meniscus distance relevant for EHL simulations?
- Fischer 2021 (p. 2): "HAMROCK and DOWSON derived a correlation between inlet meniscus distance and resulting film thickness for oil lubricated contacts in state II [61]. To apply this equation, the inlet meniscus distance must be determined by experiment or numerical simulation."
- Nogi 2015 (p. 64): "Hamrock and Dowson (H-D) [2] proposed formulas for the starved EHL film thickness as a function of the inlet meniscus distance ('inlet distance'). However, the usability of such formulas is limited since the inlet dist[ance is unknown]".
- Fischer 2023 (§3.3.2, Engl.): "the determination of the meniscus distance is a major challenge, because it cannot be detected in rolling bearing operation. At replacement systems, such as the ball/disc tribometer, the measurement of the meniscus distance at the single contact is only possible by means of complex optical methods".
- LL-deck (slide 10): Telos EHL simulations set a rectangular meniscus at "xmin = −5, −2, −1" as the inlet boundary.

### 4.5 Why is the shape of the meniscus relevant, not only its distance?
- Zhang 2024 (p. 46): "In the CFD-SEHL simulation, the pressure build-up positions follow the concave meniscus shape. In the models by Fischer et al. [20] and Nogi [65], the minimum distance between the concave meniscus and the contact center is defined as the meniscus distance (m). The starved Hamrock-Dowson equation (H-D eq.) uses a straight-line meniscus assumption; therefore, the pressure build-up starts from this meniscus distance (m) […]. In contrast, in the CFD-SEHL simulation, the pressure build-up at the contact sides starts in front of m. Consequently, the calculated results using the starved Hamrock-Dowson equation give underestimated film thicknesses".
- Zhang 2024 (p. 44): "The differences between the current CFD-SEHL model and the calculation results in [20] emphasize the importance of the meniscus shape with respect to film thickness".
- Zhang 2024 (p. 53–54): "the film thickness profile is sensitive to the meniscus […]. Even a minor error in the meniscus calculation can lead to significant changes in film thickness. Therefore, for accurate prediction of the film thickness profile, replenishment from side bands should be considered."
- Fischer 2021 (p. 7): "The position, where the oil band fills the gap between ball and track surface (oil band meniscus position mband) plays a significant role […]. The oil band meniscus position defines the formation of the entire inlet meniscus boundary and thus, determines the meniscus distance in front of the contact."
- LL-deck (slide 11): "Meniscus can also be curved".

### 4.6 How does the meniscus look in simulations?
- Fischer 2021: butterfly shape in state II with a concave inlet meniscus, two oil bands, and the oil band meniscus position m_band (Figs. 3, 9–11). State I is "enclosed".
- Zhang 2023 (p. 5): "In front of the contact, side bands separate after filling the contact clearance at oil band meniscus position (mband). […] part of the oil flows transversely to the center region by the capillary forces/surface tension force [35] and then is dragged into the concentrated ball-raceway contact […]. This flow is referred to as in-contact replenishment from side bands, which results in a concave meniscus in front of the contact." Zhang 2023 (p. 6): "At u = 391.1 mm/s, a convex meniscus presents in front of the contact."
- Nogi 2015 (p. 72–73): "In the inner part of the track, the cavitation boundary is approximately straight and extends obliquely downstream from the Hertzian circle […]. On the other hand, the meniscus on both sides of the track is elliptical and mostly determined by the amount of oil".
- Chen 2023 (p. 9): "it can be classified into four flow patterns, which are named single tail flow, double tail flow, butterfly flow, and tunnel flow".
- Chan 2007 (Abstract): "an accumulation of oil and vapour forming a reservoir at the inlet to the conjunction. Within it was a vortex attached to the stationary surface, just downstream of which, the main pressure distribution commences."

### 4.7 How does the meniscus look in experiments?
- Fischer 2021 (p. 4–5): EHD2 tribometer, "a steel ball with a diameter of 19.05 mm is loaded against a plane glass disc with 47 N, so that a HERTZian pressure of 700 MPa is obtained. Above the EHD-contact, an optical device is mounted, which records the EHD-contact as well as the inlet meniscus distance through the glass disc." "With a meniscus distance of 1.06 mm, which is approx. 5% higher than the experimentally determined meniscus distance, the simulation result is in good agreement with the experiment."
- Chen 2024 (p. 7, Fig. 7, PAO40, LIF): at 0.005 m/s "single tail flow"; at 0.01 m/s "The inlet meniscus concaves towards the contact zone while maintaining a certain distance from the contact center. This flow pattern can be referred to as butterfly flow. […] as the speed increases, the distance between the inlet meniscus and the contact center decreases." At 1 m/s "the inlet meniscus meets the outlet meniscus […]. This flow pattern is referred to as tunnel flow."
- Chen 2022b (p. 6), inside a real ball bearing: at 50 rpm "single tail flow"; at 100 rpm "the outlet meniscus of the outer oil reservoirs ruptured and the inlet meniscus concaved, which is referred to as the butterfly oil reservoir and butterfly flow"; at 200 rpm "a tunnel was formed along the rolling contact trace".
- Zhang 2024 (p. 41): "Under starvation […], both the experimental result and simulation result show a similar pattern, with a film thickness reduction along the center line of the contact. This position corresponds to the point where the meniscus is closest to the contact circle."

### 4.8 How can the film thickness be calculated from the meniscus distance (Fischer, after Hamrock and Dowson)?
Fischer 2023 (p. 22, Eqs. 3.13 and 3.14):

m* = [1 + 3.06 · (h_c,ff · R_x / a²)^0.58] · a

h_c,s = h_c,ff for m > m*;  h_c,s = h_c,ff · ((m − a)/(m* − a))^0.29 for m ≤ m*

"Das Auftreten von Starvation kann somit bei m = m* bestimmt werden. Die Schmierfilmdicke wird nach HAMROCK und DOWSON [HAM77A], [HAM77B] in Abhängigkeit des Meniskusabstandes wie folgt berechnet" (p. 22).

**What is necessary** (from Fischer 2023, pp. 19–22): h_c,ff from Eq. 3.6 (so η0, α_p, u_Roll, F, E1, E2, ν1, ν2, R_x, R_y), the Hertzian semi-axis a in rolling direction, R_x, and the meniscus distance m. Fischer 2023 (p. 65, Eq. 6.12) supplies m from CFD:

m_CFD = 1.447 · e^(−2.406·Ca^0.719) · cos(θ)^−0.251 · ((V_oil/L_track)·10^−6)^0.412, with the condition m_CFD > a (mild starvation), R² = 95.83 % (p. 66).

Zhang 2024 (p. 19, Eq. 3-8) quotes a second published Fischer fit: m_Fischer = 4.533 e^(−2.571·Ca^0.384) · cos(θ)^−0.249 · ((V_oil/L_Track)·10^−6)^0.446.

CR-deck (slide 35), on its validity: "Gültigkeitsbereich alleine für m > a. Bei m nahe a sinkt die Schmierspaltdicke schnell auf kleine Werte."

---

## 5. Physical effects

### 5.1 Driving forces for the displacement of oil
- Fischer 2023 (§3.2.3, Engl.): "The bleeding oil present in the track […] is displaced when the rolling elements roll over and then flows back so that it is available for the next contact [CHI74]."
- Fischer 2021 (p. 7): "At higher speeds and viscosities, the oil bands are displaced further to the sides (z-direction). Due to the radius of the sphere, the gap between ball and track surface grows in z-direction. Hence, the oil band meniscus position is shifted downstream".
- Chen 2022a (Abstract): "The force extraction shows that the pressure gradient force caused by Sommerfeld pressures has different directions at the outlet and inlet zones. They tend to attract the outlet meniscus into the low-pressure area while pushing the inlet meniscus out of the high-pressure area. As a result, the oil layer will leave and migrate out of the rolling contact traces."
- Zhang 2024 (p. 45): "the pressure difference at the inlet leads to accelerated oil flow in the inlet region".
- OD-deck (slide 6), Level 1 (whole bearing): "Centrifugal force flow; Displacement of oil; Transport via component surfaces (kinematics + geometry); Scraping at cages". Level 2 (around the contact): "Oil displacement by motion and pressure".

### 5.2 Driving forces for replenishment
- Fischer 2023 (§3.2.4, Engl.): "Driven by surface tension, displaced oil flows back from the lateral oil belts to the center of the raceway after a rollover (OCR) [GER08], [KOS17]. In the case of CCR, the oil is kept in contact near the contact by capillary forces and surface tensions due to the low gap height and forms the butterfly shape".
- Nogi 2015 (p. 65): "It is important that flow from the sides of the meniscus toward the center of the track occurs in both the inlet and the outlet region. This is called 'reflow' in this paper."
- Shetty 2024 (Summary): "Contact replenishment is caused by the capillary action around the ball-ring groove contacts. This replenishment is enhanced in the presence of vibrations which cause the balls in the bearings to oscillate curvilinearly on the tracks."
- Gao 2022 (Abstract), stationary bearing: "replenishment in the stationary bearing can be positively influenced by the decrease of viscosity, the increase of surface tension coefficient and the initial oil layer."
- Fischer 2021 (p. 5), additional effects in experiments: "Centrifugal forces and ball spinning in the experiment additionally affect the replenishment and thus, the formation of the inlet meniscus [78–80]."

### 5.3 In-contact vs out-of-contact replenishment: how are they different?
- Fischer 2023 (§3.2.4, Engl.): "According to JACOD et al. [JAC99], the lubricant supply is determined depending on the distance to the contact in the so-called out-of-contact and close-to-contact replenishment (OCR and CCR). […] A relevant lubricant supply by OCR replenishment requires very low rollover frequencies for a sufficiently long replenishment time […]. However, due to the high rollover frequencies in typical rolling bearing applications, the time intervals between contacts are short, so that the CCR dominates the lubricant supply in most cases. The oil supply by the CCR is quantified by the meniscus distance m to the center of contact".
- Zhang 2023 (p. 4): "It has been experimentally [14] and numerically [35] shown that replenishment is a close-to-contact phenomenon and is negligible on the tracks between over-rollings."
- Cen 2020 (Abstract): "replenishment is not significant on the tracks in-between the balls but […] it is a local phenomenon."
- OD-deck (slide 12): "in-contact replenishment by surface tension effects (gap dependent); out-of contact replenishment (neglected by some authors)"; "level 2 only takes into account the effects around the EHL-contact, this is sufficient for ball-on-disc EHL (low speed) but level 1 is needed for the whole bearing (operating at high speed)".

### 5.4 How can we investigate them with our CFD simulations?
- Fischer 2021 (p. 3): "To simulate the effect of oil displacement and replenishment due to over rolling of two balls in series, the periodic boundary condition cyclic is applied. Thus, the flow fields, including pressure, velocity and oil/air distribution, at outlets of ball and plane are projected onto the inlets. This method allows to consider the effect of lubricant displacement and replenishment between two contacts by modelling only one contact."
- Zhang 2024 (p. 37–38): "In Fischer's CFD model, the simulation domain is extended to consider the out-of-contact replenishment. However, if this extended simulation domain is coupled with the surface deformation model […], a huge simulation time will be required. […] Therefore, the simulation domain for in-contact replenishment is focused in this work".
- CR-deck agenda (slide 32): "Cyclic boundary conditions" listed under "Discussion about modelling".
- Consequence for our study, taken from the quotes above: a cyclic domain of one ball pitch covers both mechanisms (Fischer 2021). A 2a × 2a domain with side-band inlets covers in-contact replenishment only (Zhang 2024).

---

## 6. The capillary number Ca

### 6.1 What is the Ca number?
- Fischer 2021 (p. 5, Eq. 9): "Ca = η·u / σ_oil,air […]. The Ca-number defines viscous forces (η•u) in relation to surface tension forces (σoil,air)".
- Fischer 2023 (p. 17, Eq. 3.4): "Diese Einflüsse sind in der Kapillarzahl Ca zusammengefasst, die das Verhältnis von Viskositätskräften zu Oberflächenspannungen an Phasengrenzen angibt".
- Chen 2022b (p. 9, Eq. 8), for a bearing: "Ca = μ_oil·U/σ = (π/60)·μ_oil·(dn)/σ, where U is the reference velocity; and d is the diameter of the inner ring bore."

### 6.2 What does a high and a low Ca mean?
- Fischer 2021 (p. 5): "for low Ca-numbers in the range of Ca < 1, which are investigated in this work, surface tension forces dominate the flow behaviour over viscous forces [75,77]."
- Fischer 2023 (p. 17): "Der Meniskusabstand verringert sich mit steigender Ca-Zahl, d.h. mit höheren Rollgeschwindigkeiten u und Viskositäten η sowie mit geringeren Oberflächenspannungen σ_oil,air."
- Zhang 2023 (p. 6): "With increasing rolling speeds, the viscous forces dominate over the surface tension force. Therefore, less replenishment results in a decrease of the meniscus distance."

### 6.3 For which kind of problems is it applicable?
- Fischer 2021 (p. 5): "For thin liquid films or coating flows with free surface, which are characterised by two-phase flow of immiscible fluids, the capillary number […] is a relevant dimensionless quantity to describe the fluid flow behaviour [75,76]."
- Fischer 2023 (§6.2.1, Engl.): "the flow of thin oil films in the vicinity of contact is dominated by surface tension forces versus inertial or weight forces due to the low gap heights in the micrometer range".

### 6.4 Which authors have used the Ca number?
Fischer 2021/2023; Zhang 2023/2024 (Ca as the model input, p. 40); Nogi 2015 ("side band, capillary number" as keywords); Chen 2022a, 2022b, 2023, 2024; Cann 2004 (Fischer 2023, p. 21: "SD = η u a/(σ h_oil) = Ca · a/h_oil"). CR-deck (slide 20): "Capillary number is taken as a similary number in all literature sources (also Lugt (experimental), Chen, ….)".

### 6.5 What is the benefit of such a number?
- Fischer 2021 (p. 5): "Moreover, the results of Fig. 5b) and c) and d) reveal that the meniscus distance m is constant for each case at constant Ca = 0.1734. Thus, the flow fields in state II show similarity at constant Ca, independent of which Ca parameter is changed."
- Chen 2022a (Abstract): "The critical points of the flow pattern transitions and the oil distribution changes are highly coincident with the contour lines of Ca."
- Chen 2024 (Abstract): "It indicates that Ca may be a critical number in the prediction of insufficient oil replenishment."

### 6.6 How do we prove that Ca describes the problem? What should we do in simulations?
- Fischer 2023 (§6.2.1, Engl.) gives the test procedure: "the physical similarity of the flow with variation of the parameters u, η, σ and constant Ca number has not yet been proven for the flow problem considered in this work. Therefore, in the following we will first examine whether the flow patterns are physically similar when the parameters u, η, σ and constant Ca number are varied. […] If the velocity u and thus the Ca number is doubled to Ca = 0.17, a change of the flow pattern from state I to state II is induced […]. The flow pattern also changes when the dynamic viscosity η is doubled or the surface tension σoil,air is halved. It does not matter which of the parameters of the Ca number is varied, the flow pattern and the meniscus distance agree in all cases shown".
- CR-deck (slide 36) questions whether this was done fully: "Ob Ca aufgedröselt wurde und u, eta sowie sigma einzeln betrachtet wurden, ist unklar." and "In den Simulationen wurde aber z.B. auch die Kontaktbreite a nicht variiert."
- Resulting test for our geometry, in the terms of the sources: hold Ca, θ and V_oil/L constant, vary u, η and σ one at a time, and compare m and m_band (Fischer 2021 Fig. 5 procedure). Then repeat at a second contact width a, which Fischer did not vary (CR-deck slide 36).

---

## 7. The video
Video not yet in the folder. This answer is pending.

---

## 8. Influencing factors from the literature

### 8.1 Ca number
See §6. Ranges used: Fischer 2021 grid study "Ca = 0.17", validation "Ca = 0.09 and Ca = 0.18", results up to "0.3321". Fischer 2023 parameter study: 46 cases (Appendix V.1). Zhang 2024 u = 152.8–422.8 mm/s at η = 0.0733 Pa·s, σ = 0.028 N/m (Table 5.1).

### 8.2 Has the wetting angle been found to be decisive for the meniscus distance?
- Fischer 2021 (p. 8, conclusion): "this work points out, that the lubricant supply is also strongly determined by the wettability. For grease compositions, which induce high contact angles between bled oil and thickener, a higher meniscus distance is obtained and the risk of starvation is reduced. This effect is minor when contact angles are changed in range θ ≤ 55° and more pronounced for contact angles θ > 55°."
- Fischer 2021 (p. 6): "In the range of 0.1661 < Ca < 0.3321, the results for contact angles 11° and 55° show no significant difference in the meniscus distance. However, at 66° the meniscus distance is significantly higher than for 11° and 55°."
- Fischer 2021 (p. 7), mechanism: "the oil band at 66° contact angle is significantly higher than at 11° contact angle. This effect induces a shift of the oil band meniscus position in upstream direction […], and thus, leads to a higher inlet meniscus distance".
- Zhang 2024 (p. 18): "Experimental results by Huang et al. [32] indicate that the presence of a thickener-rich layer can considerably increase the contact angle between the base oil and the contact surface […]. However, questions remain regarding the correlation between film thickness and contact angle."
- Fischer 2023 (§3.2.4, Engl.): "the influence of the contact angle on the meniscus distance has not yet been investigated and is therefore examined in more detail in this work."

### 8.3 Wetting angle used in each simulation

| Author | θ in the simulation | Quote |
|---|---|---|
| Fischer 2021 | 11°–66° (grid study 11°); experiment 8° | "the contact angle is set to θ = 11°"; "a static contact angle of 8.0° is measured for PAO oil on the glass disc" |
| Fischer 2023 | 11° reference; oleophilic range 0°–90° | "the selected contact angle represents the wetting behavior of PAO base oil on a steel surface [KAL14]" (§6.2.1, Engl.); "Da in dieser Arbeit ausschließlich oleophile Oberflächen und damit ein Kontaktwinkelbereich von 0° ≤ θ ≤ 90° betrachtet werden" (p. 65) |
| Zhang 2023 / 2024 | 25° | Table 1 / Table 5.1 "θ 25°"; "θ was set according to the experimental result of PAO oil by Huang et al. [32]" (2024, p. 39) |
| Zhang (load study, CR-deck slide 23) | 8° | "V_oil = 10 µL, u = 300 mm/s, θ = 8°, η = 73.3 mPa·s" |
| Chen 2023 | 1° | "To eliminate the differences caused by the wettability in this simulation, the oil–solid contact angle is consistently set as 1° everywhere." |
| Nogi 2015, Cann 2004 | not a model parameter | the SD and Nogi formulas contain no θ (Fischer 2023, p. 21: Eqs. 3.11–3.12) |

### 8.4 Influence of the wetting angle in the formulas describing starvation
- Fischer 2023 (Eq. 6.12): factor cos(θ)^−0.251. Zhang 2024 (Eq. 3-8): cos(θ)^−0.249.
- Fischer 2021 (Eq. 10–11): flow-state index "FS = Ca^2.1 cos(θ)", transition "0.0058"; "if the contact angle is increased, the transition can be shifted to higher Ca-numbers".
- Zhang 2024 (Eqs. 5-18, 5-19): side-band radius R_sb = √((V_oil/L_track)/(2θ − sin 2θ)) and height H_sb = R_sb·[1 − cos θ]. θ enters the starvation-degree fit through H_sb (Eq. 5-23: h_s,c/h_ff,c = (2.88·H_sb/(Ca·a))^1.31).
- Fischer 2023 (§3.3.2, Engl.), Nogi and Cann models: "Another influence on the formation of the lubricating film that is not taken into account in the models presented is the wetting behavior."
- Conclusion in the sources' words: Fischer 2023 (§3.4, Engl.): "the influence of the wetting behaviour on the meniscus spacing has not yet been proven." Fischer 2021 shows that θ matters mainly above 55°. The sources span 1° (Chen) to 66° (Fischer), so extremes at both ends are needed to bracket all published cases.

### 8.5 Oil amount: was it investigated, and how is it described?

| Author | How oil amount is expressed | Quote |
|---|---|---|
| Fischer 2021 | total volume in the domain (µl) | "an oil volume of 1.27 μl is applied for the simulations"; "3.48 μl"; "if the oil volume for a simulation at Ca = 0.1272 is stepwise increased, a higher meniscus distance is achieved" |
| Fischer 2023 | oil-volume-to-track-length factor V_oil/L_track (µl/mm) | "Die Einführung eines Ölvolumen-Laufbahn-Faktors V_oil/L_track in µl/mm ermöglicht die Anwendung der Gleichung auf Systeme mit unterschiedlichen Kontaktabständen" (p. 65) |
| Zhang 2023/2024 | inlet cross-section area of the side bands | "In this work, the oil volume is represented by the inlet cross-section area. A higher cross-section area means more oil entering into the vicinity of the contact." (2023, p. 4) |
| Nogi 2015 | dimensionless initial film thickness | "The dimensionless inlet distance strongly depends on the amount of oil replenished from the side bands to the inlet, and increases as the dimensionless initial film thickness increases." (p. 73) |
| Cann 2004 | oil height h_oil | Nogi 2015 (p. 64) on Cann: "hi is defined as 'the amount of oil present in the vicinity of the track.' Since it is calculated as the volume of the applied oil divided by the width and the length of the track" |
| Chen 2023 | initial layer thickness | "The initial oil distribution is set as an even oil layer with a thickness of 200 μm on the inner and outer raceways." |
| LL-deck | volume per bearing | "Oil = ISO VG 46, 500µl oil volume"; "Small oil amounts lead to starvation from the start" |
| Shetty 2024 | grease fill ratio | "6209 bearings are filled up to 30%, 15%, and 7.5% of the free volume"; "After the churning phase, the self-induced temperatures and film thicknesses are the same irrespective of initial grease amount in the bearing." |

**Why do the authors use µl/mm?** Fischer 2023 (p. 65, above): it "ermöglicht die Anwendung der Gleichung auf Systeme mit unterschiedlichen Kontaktabständen" (it makes the equation applicable to systems with different distances between contacts). Fischer 2021 (p. 2): "Since, the oil film height in an application is difficult to determine, but the available oil volume can be estimated from the amount of applied lubricant, in this work the oil volume is considered for the determination of the meniscus distance." Fischer 2023 (§6.3.2, Engl.): in the tribometer "Ltrack is formed from the sum of the circumferential length of the track of Udisc and the circumference of the ball Uball".

**What should we do?** In the sources' terms: specify our oil amount as V_oil/L_track in µl/mm with L_track equal to one ball pitch, which makes it directly comparable with Fischer 2023 Eq. 6.12. Record the equivalent side-band cross-section (Zhang 2024, Eqs. 5-18 and 5-19) as well.

### 8.6 Contact width: in rolling direction or orthogonal to it?
- Fischer 2023 nomenclature (p. IV): "a: HERTZsche Halbachse in x-Richtung" (rolling direction), "b: HERTZsche Halbachse in z-Richtung" (orthogonal). The meniscus distance is normalised with a: "equal to the HERTZ semi-axis in the x-direction a" (§3.2.4, Engl.).
- Cen & Lugt (via Fischer 2023, §3.3.3, Engl.): the film thickness "depends on the rolling speed u, the base oil viscosity η, the HERTZ semi-axis b orthogonal to the rolling direction". Cen 2020 (Abstract): "Hertzian semi-contact width".
- Cann 2004: the SD number uses "the HERTZ contact radius a" (Fischer 2023, p. 21).
- CR-deck (slide 30): "How strong is starvation influenced by the half contact width (change by osculation and load)". Slide 46: the Brno contacts have "Same contact width": a ≈ 554–555 µm and b = 60.5–135.6 µm.
- Answer: the meniscus literature (Hamrock–Dowson, Fischer, Zhang, Nogi, Cann) uses a in the rolling direction. The bearing film-thickness work (Cen & Lugt) uses the semi-width b orthogonal to it.

---

## 9. Geometrical setup

### 9.1 Which geometry did each author use, and how does it differ from real bearings?

| Author | Geometry | Gap in the contact | Quote |
|---|---|---|---|
| Fischer 2021/2023 | ball (R = 9.525 mm) over a plane with a simplified curved groove 0.1 mm deep × 3.6 mm wide; half model, 20 mm × 4 mm | constant 2.0 µm, rigid | "a simplified curved groove is modelled, so that the impact of the grease track geometry on the bled oil flow is taken into account"; "The lubrication gap between ball and plane is set to a constant height of 2.0 μm" |
| Zhang 2023/2024 | deformable ball on a rigid plane; domain 2a × 2a | from EHL deformation (Boussinesq), load 47 N | "The geometry of a deformable ball surface against a rigid plane is simulated in this work" |
| Nogi 2015 | EHL point contact (Reynolds/Elrod) and ball-on-disc experiment | EHL solution | numerical EHL, "validated with the experimental results" |
| Chen 2022a/b, 2023 | 1/18 sector of a full ball bearing with ball, cage and rings | constant 10 µm | "Constant gaps of 10 μm have remained between the surfaces of the ball and rings to allow the oil and air to flow through contact regions." (Chen 2023, p. 4) |
| Chan 2007 | rigid sphere partially immersed in a thin oil film | rigid | "the full Navier–Stokes equations are used on a simpler rigid isoviscous sliding point contact" |
| Brno rig (CR-deck, slides 29–31, 46) | steel ball against a glass ring with a groove, "Testing with curved surface", "Bearing similar to bearing 6314" | real Hertzian gap | "Ring groove 13,2"; conformity 0.52 / 0.55 / 0.58 with "D ball 25,4 / 24,0 / 22,8", "load, N 12,5 / 40 / 71", "P max, MPa 178 / 328 / 450", "a, um 554 / 555,9 / 555,3", "b, um 60,5 / 104,6 / 135,6" |
| Real DGBB (STT p. 268) | ball in a groove | real Hertzian gap | "r_a ≈ 0,53 · D_w", "r_i ≈ 0,52 · D_w" |

**Difference to real bearings, in the sources' words**
- Fischer 2021 (p. 5): "in the experiment a rotating plane disc is used, in comparison to the non-rotating and curved surface in the simulation model. […] it is assumed, that the curved track geometry in the CFD-model affects the lubricant distribution."
- CR-deck (slide 47): "Real geometry should be used as capillary forces depend on the contact geometry. […] The deformation has an influence on the Hertzian contact zone and the zone around the contact. The film thickness should influence the result furthermore".
- CR-deck (slide 34): "Der Spalt sollte realistische Werte annehmen, da sich mit dem Spalt die Kapillarkräfte ändern".
- Fischer 2021 (p. 7): "Due to the radius of the sphere, the gap between ball and track surface grows in z-direction."

### 9.2 What does the gap look like in the literature vs in practice?
- Brno grooved contact (CR-deck slide 46), gap at 1 mm from the centre: "1.2µm bei 1mm von Center" (conformity 0.52), "4µm bei 1mm" (0.55), "9µm bei 1mm" (0.58).
- **[own estimate, not from a source]** Transverse gap of a rigid ball at z = 1 mm, h ≈ z²/2 · (1/R_ball − 1/R_groove):
  - Zhang, ball on flat plane, R = 9.525 mm: h ≈ 1²/(2·9.525) ≈ 52 µm.
  - Fischer, ball in a 0.1 mm × 3.6 mm groove (R_groove ≈ (1.8² + 0.1²)/(2·0.1) ≈ 16.25 mm): h ≈ 0.5·(1/9.525 − 1/16.25) ≈ 22 µm.
  - Brno, conformity 0.52 (R_ball = 12.7 mm, R_groove = 13.2 mm): h ≈ 0.5·(1/12.7 − 1/13.2) ≈ 1.5 µm, which is consistent with the 1.2 µm on slide 46.
  - The capillary gap beside the contact is therefore about 15 to 40 times narrower in a real groove than in the ball-on-flat and ball-on-shallow-groove models.
- Chen 2023: the gap in the contact region itself is "Constant gaps of 10 μm", five times Fischer's 2 µm.

### 9.3 Conclusion on the geometry (from the sources)
- CR-deck (slide 31): "In front of groove-ball, we will investigate ball-disc configuration to check similarity to investigatons of Zhang / Fischer."
- CR-deck (slide 36): "In den Simulationen wurde aber z.B. auch die Kontaktbreite a nicht variiert. Aus dem Grund ist fraglich, ob sich die Ergebnisse einfach übertragen lassen."
- Fischer 2021 (p. 7): "NOGI et al. [58] show, that the displacement of oil flow and thus, the meniscus distance is also affected by contact ellipticity. Hence, it is assumed, that the geometry of the rolling contact has additional impact on the transition number FS_trans."

---

## 10. Typical film thickness in a rolling bearing

| Source | Condition | Film thickness |
|---|---|---|
| Fischer 2023 (p. 54) | ball-on-disc, greases and base oils | "Schmierfilmdicken, die im Bereich 0,01 bis 0,25 µm liegen" |
| Fischer 2021 (p. 3) | literature | "measured ranges like 0.1–1.0 μm presented in Refs. [37–39]" |
| Zhang 2024 (p. 49) | 47 N, 361.7 mm/s, starved | "the starved film thickness decreases by about 62 nm (−37%)" |
| Shetty 2024 (p. 32, Fig. 5.1) | 6209 DGBB, 513 N axial, 61 °C, LiM-100-2.5 grease | read from plot: ≈ 0.2 µm at 500 rpm, ≈ 0.5 µm at 4000 rpm, ≈ 0.7–0.78 µm at 8000–12000 rpm |
| LL-deck (slide 18) | Telos EHL, fully flooded (x_min = −10) | ≈ 0.34 µm (1 m/s) to ≈ 1.79 µm (10 m/s), read from plot |
| Learnings.docx (Fischer notes) | — | "2 um is chosen coz (reported film thicknesses were 0.01 to 0.24 um)" |

---

## 11. Simulation of the contacts

| | Fischer 2021/2023 | Zhang 2023/2024 | Chen 2022a/b, 2023 |
|---|---|---|---|
| Code | OpenFOAM, "solver InterFlow […] geometric VOF method, called IsoAdvecor" | OpenFOAM, isoAdvector, "GAMG matrix solver with DIC smoother", tolerance 10⁻⁷ | ANSYS Fluent, "CICSAM", "PISO", "Time step is controlled by Courant number" |
| Equations | continuity + Navier–Stokes, VOF α, CSF surface tension, Young contact angle; "incompressible, isothermal and iso-viscous NEWTONian fluids" | the same, plus "Roelands equation […] to model the pressure-viscosity relation" and a Boussinesq elastic deformation with a load balance (Eqs. 7–11) | continuity, momentum, VOF, CSF; "incompressible, laminar and isothermal flow" |
| Gap modelling | constant 2.0 µm, rigid: "a smaller gap height has a negative effect on the mesh quality and thus, on the simulation stability" | gap from deformation: "two-way coupling simulation by combining the two-phase flow and surface deformation" | constant 10 µm between ball and rings |
| Grid | blockMesh hexahedra; N1 = 396,064, N2 = 186,588, N3 = 93,752; "the medium grid is used"; GCI "0.3%" (N1), "2.4%" (N2) | "the mesh cell numbers were 140, 12, 140 in x, y, z direction" (235,200 cells; 12 across the gap) | "the element amount was tested and chosen as 364,704" |
| Domain | half model, 20 mm × 4 mm, cyclic | "the model size in both the flow and cross-flow directions was set to 2a" | 1/18 bearing sector |
| Effort | not reported in the pages read (pp. 3–5 of Fischer 2021; pp. 52–56 of Fischer 2023) | "it is expensive in terms of time to simulate the huge amount of conditions" (2024, p. 56); run times not reported | not reported |

- Do we expect the simplifications to be too strong? Zhang 2024 (p. 25): "Fischer's CFD model […] can simulate the oil flow in the vicinity of a rolling contact. However, the elastic deformation of contacting surfaces is not considered, leading to significant deviations of the film thickness under severe starvation". CR-deck (slide 50): "Zhang has done his tests with considering the deformation (half space theory). This seems to be relevant for severe starvation (when the meniscus reaches the Hertzian contact). A simplified approach might be good enough as mild starvation is more in the focus than severe starvation". Fischer 2021 (p. 3): "it is assumed that the film thickness has a minor influence on the meniscus distance, as it can be seen from the analyses in Ref. [57]."
- Learnings.docx (supervisor discussion): "We need not consider, pressure deformation through the ns eqns, as they will take more time, we could instead simply calculate the hertzian area pressure with existing formula depending on a, b, So our new model would be more accurate than Fischers, but less precise than Zhangs."
- Sadeghi 2024 (p. 2): "To accurately capture these starvation effects, the volume of fluid (VOF) approach is commonly used due to its accuracy in capturing the oil–air interface [52]." Also: "the precision of the CLS-VOF model comes with significantly higher computational time, making it impractical for REBs."
- Which setup fits real contacts? Only Chen models a real bearing, but with a 10 µm gap and θ = 1°. Fischer and Zhang model a ball on a flat or shallow-groove plane. None uses the real groove conformity (§9).

---

## 12. Do the authors agree?

**Where the results are similar**
- Zhang 2023 (p. 5): "This oil distribution field agrees well with the simulation results by Fischer et al. [22, 23], in which the film thickness is assumed as a fixed value."
- Fischer 2021 (p. 6): "The decrease of meniscus distance with increasing Ca-number is in accordance with results from NOGI et al. [53,57,58]."
- Zhang 2024 (p. 44): "the experimental and calculated values in [20] are in good agreement for fully flooded conditions and the onset of starvation."
- Chen 2024 and Chen 2022a: flow patterns and the meniscus distance scale with Ca, as they do in Fischer's work.

**Where the results differ**
- Film thickness under starvation. Zhang 2024 (p. 44): "For a speed at u = 361.7 mm/s, the calculation result in [20] underestimates the film thickness by 21 nm (18%). At u = 391.1 mm/s, the meniscus predicted in [20] reaches the contact circle, and severe starvation occurs […]. The calculation results in [20] show significant deviations in comparison to the experimental observations. This is one of the main limitations of Fischer's calculation method." With CFD-SEHL "a maximum error under starvation of 10 nm (−7.7%) at 422.8 mm/s".
- Influence of load on the meniscus distance. Fischer 2023 (§3.2.4, Engl.): "The load, on the other hand, has only a minor influence on the meniscus distance [NOG15A]." Fischer 2023 (§6.3.1, Engl.): "With an increase in force from 10 to 100 N, the influence on the meniscus distance according to Eq. 3.12 is less than 1.0 %." Against this, Zhang's load study (CR-deck slide 23, Zhang Fig. 27, V_oil = 10 µL, u = 300 mm/s, θ = 8°): at F = 47 N "m = 0.000229m", m_band = 0.699 mm; at F = 20 N "m = 0.000727m", m_band = 1.067 mm. "Force: factor 2.35; Meniscus distance: factor 3.17". CR-deck conclusion: "Load has a relevant influence on starvation. It must be possible to take it into account."
- Out-of-contact replenishment. Fischer models it with a cyclic domain. Zhang and Cen & Lugt treat it as negligible (§5.3).
- Bearing vs single contact. Cen 2020 (Abstract): "The relation between film thickness and the product of speed, viscosity and contact size is different from what is found in single contacts."
- Meniscus distance range. CR-deck (slide 36): "Es wurden offensichtlich stets grosse Meniskusabstände errechnet." CR-deck (slide 26): "We have a different simulation approach with limitations. In which range of meniscus distance is the result the same like in the work of Zhang?"

---

## 13. Pressures in an EHL contact

### 13.1 Where does the pressure occur and how high is it?
- STT (p. 584): C0 is reached at "for roller bearings, 4000 N/mm²; for ball bearings, 4200 N/mm²; for self-aligning ball bearings, 4600 N/mm²".
- LL-deck (slide 19): bearing load cases with Hertzian pressures of "1714", "1206", "2904" MPa.
- Fischer 2021 (p. 4): ball-on-glass-disc, "a HERTZian pressure of 700 MPa". Fischer 2023 (§6.3.2, Engl.): "pressure p = 700 MPa".
- Brno (CR-deck slide 46): "P max, MPa 178 / 328 / 450".

### 13.2 Is there pressure outside the Hertzian contact?
- Nogi 2015 (p. 70): "The pressure outside the contact is slightly different from that in the fully flooded regime but compared with the Hertzian pressure, it is too small to be clearly seen in Fig. 5 (a)."
- Zhang 2024 (p. 47): fully flooded "The pressure build-up starts relatively far upstream of the contact and has a near-zero pressure gradient"; starved "the starved pressure build-up can only begin after the meniscus".
- Fischer 2023 (p. 54): in the rigid-gap model "Der Druckverlauf stellt sich folglich nach der hydrodynamischen Theorie ein [SNA67], sodass nach einem Anstieg der Druck ab der Kontaktmitte bis zum Kontaktaustritt negative Werte ausweist."
- Chen 2022a (Abstract): "the pressure gradient force caused by Sommerfeld pressures has different directions at the outlet and inlet zones."

### 13.3 Pressure distribution in the different sources
- Zhang 2024 (p. 47–49): "the predicted pressure map is separated into two parts: a high-pressure zone at the side around z = 0.07 mm and a low-pressure zone at the center"; "To achieve a similar load-carrying capacity, the starved pressure becomes higher on the sides".
- LL-deck (slide 13): "pressure build-up starts closer to Hertzian contact; film thickness reduced".
- Zhang 2023 (p. 2): "This results in an increase of pressure at the contact sides in comparison to the pressure under fully-flooded conditions [17]."

### 13.4 Pressure-driven flow (Zhang): is it relevant to us, and can we estimate it?
- Zhang 2024 (p. 45): "the side bands flow along the x-axis because of the rolling surfaces, and the pressure difference at the inlet leads to accelerated oil flow in the inlet region."
- Chen 2022a (Abstract): the pressure-gradient force pushes "the inlet meniscus out of the high-pressure area".
- Fischer 2023 (§6.3.1, Engl.): "Since the oil volume flow through the contact is negligible in relation to the total oil volume flow, it is assumed that the change in volume flow as a function of the lubricating film thickness hc,ff does not affect the meniscus distance."
- Estimate: no source gives a numerical estimate of the pressure-driven flow outside the contact. **MISSING INFORMATION NEEDED: the pressure field from our own simulation (or a Reynolds-based inlet estimate) to size the pressure-driven flow against the capillary flow.**

---

## 14. Chinese-university publications (Beijing Institute of Technology group)

- **Do they determine the meniscus distance?** No numerical meniscus distance is reported in the pages read (Chen 2022a pp. 1–11 and appendix; Chen 2022b pp. 1–9; Chen 2023 pp. 1–15; Chen 2024 p. 7 and Fig. 7, checked on the rendered page). Chen 2024 reports only the trend: "as the speed increases, the distance between the inlet meniscus and the contact center decreases". Their measures are flow patterns, oil volume in sub-regions and the replenishment ratio RR.
- **Is the grid accurate enough?** Chen 2023 (p. 5): "The meshes near the boundary surfaces and around the contact regions are denser than that of other regions […]. Based on several tests, the amount of elements is chosen as 364,704 in consideration of both the accuracy and the computational efficiency." The appendix of Chen 2022a checks convergence of "the positive pressure at the same position in the inner contact region" and the oil volumes. The model uses a "constant contact gap of 10 µm" and a contact angle of "1°". The number of cells across the gap is not reported in the pages read. With a 10 µm gap, five times Fischer's 2 µm, and 364,704 elements for a 1/18 bearing sector, the contact inlet is not resolved at the scale on which m is measured.
- **Use for our study (per the supervisor):** oil distribution inside bearings and around the contact only. Chen 2022b (Abstract): "most of the oil layer adhering to the component surfaces is not directly involved in lubrication of the contact regions. The thickness of the oil layer along the rolling contact trace decreases markedly as the decayed area appears. The oil layer decay severely weakens the oil replenishment, and its degree increases with the capillary number Ca." Chen 2022a (p. 8): "when the speed is high enough, the oil will further migrate to the outer ring through cage pockets."

---

## 15. Grease vs base oil (for the decision to exclude Zhang's grease method)

- Zhang 2024 (p. 59): "accurately measuring the bled oil volume for grease-lubricated rolling contacts is challenging in tribometer setups and nearly impossible in practical applications. Therefore, a model to determine the bled oil volume during overrolling is necessary but currently unavailable. […] Both issues will be addressed in this chapter, by assuming the thickener as a porous medium". Zhang 2024 (p. 58): "a chaotic behavior of grease lubrication has been observed in the literature [101], indicating local film breakdowns."
- Fischer 2021 (p. 1): "results in Refs. [45,46] reveal, that the lubricant properties, of bled oil are similar to those of pure base oil although the viscosity might be different. For this work, it is assumed, that the fluid flow behaviour of base oil, i.e. the mechanisms of pure base oil replenishment can be transferred to bled oil."
- Fischer 2018 (p. 11): "Since the viscosities at 40 °C of the pure base and bleed oils does not significantly differ, a formation of a higher film thickness by the bleed oil in comparison to the base oil could not be identified for the lubricants examined in this study."
- Fischer 2023 (§3.2.4, Engl.): "a hydrodynamic lubricating film can only be built up by the bled oil. If the contact is not provided with sufficient bleed oil by replenishment, starvation occurs."
- Zhang 2023 (Abstract): "Grease releases oil to separate the contacting surfaces by forming a stable oil film".
- Fischer 2023 (§3.2.2, Engl.), on rheology models: they "only apply to the case of re-lubricated contacts, where the grease is continuously supplied to the contact".
- LL-deck (slide 23): a grease-filled 6207 in the bleeding phase gives "Similar friction for grease: during the bleeding phase at 4000rpm the frictional moment is ca. 1Ncm", close to the oil-starved values on slide 22.
