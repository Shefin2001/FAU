# 1 Introduction

## 1.1 Starvation at low oil volumes and the problem of this thesis

Most rolling bearings run on a small, fixed amount of lubricant that is never renewed. More than 90 % of all rolling bearings are grease lubricated [1,2], and in a grease-lubricated bearing the film in the rolling contacts is built by the oil that the grease releases, not by the grease itself [1,3]. Once this oil is displaced from the track faster than it flows back, the film between ball and raceway becomes thinner than the fully flooded value used in bearing design. The literature calls this state starvation [3]. Citing Schaeffler, Fischer reports that ineffective lubrication causes about 55 % of all premature rolling bearing failures [2], and Cen and Lugt show that sealed-for-life bearings already run starved at relatively low speeds [4].

Starvation lowers friction as well as film thickness. In a 6207 deep groove ball bearing filled once with 500 µl of ISO VG 46 oil and run at 7000 rpm under 200 N axial load, the frictional torque fell from 9.5 N cm to 1.5 N cm, that is to 16 % of its initial value, and fewer than 5 µl of the oil remained at the contacts at the end of the test [5]. In grease-lubricated 6209 bearings, Shetty found that after the churning phase the film thickness no longer grows with speed but stays almost constant, held there by a balancing replenishment mechanism [6]. Both observations point to the same controlling quantity: the amount and position of the oil directly in front of each contact.

That position is described by the inlet meniscus distance $m$, the distance from the contact centre to the concave boundary between oil and air in front of the contact [3]. Once $m$ drops below a critical value, the film thickness falls [3]. Every model reviewed here that predicts $m$ from operating conditions was derived for a single ball rolling on a flat or shallowly grooved plane [2,3,7,8]. A real deep groove ball bearing has a different geometry, because its raceway groove closely follows the ball with a groove radius of about 0.52 to 0.53 times the ball diameter [9]. In the Brno groove-ball test rig, whose dimensions we replicate, the gap beside the contact is 1.2 µm at 1 mm from the contact centre for a conformity of 0.52 [10]. Beside a ball of the size used by Fischer and Zhang on a flat plane, the same gap is about 52 µm (Section 1.8). For this conformity, the oil that feeds the meniscus therefore sits in a capillary gap more than an order of magnitude narrower than the one on which the meniscus formulas were fitted.

The two ball-on-disc studies also disagree on what moves the meniscus. Fischer derives from Nogi's formula that raising the load from 10 N to 100 N changes $m$ by less than 1 % [2], while a load study by Zhang, as reproduced by Schaeffler, shows $m$ growing from 0.229 mm at 47 N to 0.727 mm at 20 N, a factor of 3.17 for a load factor of 2.35 [10]. For the film thickness, Zhang finds that Fischer's inlet meniscus method underestimates the starved central film by 21 nm (18 %) at 361.7 mm/s and fails once the meniscus reaches the contact circle [7]. Our aim is to determine how the meniscus distance, the meniscus shape and the oil volume around the contact of a real deep groove ball bearing respond to the capillary number, the wettability, the surface tension, the load and the film thickness. Sections 1.2 to 1.4 cover the physics of the contact, Sections 1.5 to 1.7 the parameters and methods of the literature, and Sections 1.8 to 1.10 the geometric discrepancy, the choice of base oil and the objectives.

## 1.2 Film formation in the rolling contacts of a bearing

The film that starvation reduces is an elastohydrodynamic (EHL) film. Oil adhering to the surfaces is carried into the contact by their motion, the narrowing gap builds hydrodynamic pressure, and the pressure-dependent viscosity of the oil keeps it from being squeezed out completely [2]. The surfaces deform elastically, run almost parallel in the middle of the contact and form a constriction with the minimum film thickness at the exit [2]. For a fully flooded point contact, the central film thickness follows from the fit of Hamrock and Dowson, as reported in [2]:

$$h_{\mathrm{c,ff}} = 2.69\, U^{0.67} G^{0.53} W^{-0.067} \left(1 - 0.61\, e^{-0.73 k}\right) R_{x} \qquad (1)$$

where $U = \eta_{0} u_{\mathrm{roll}}/(E_{\mathrm{red}} R_{x})$, $G = E_{\mathrm{red}} \alpha_{p}$ and $W = F/(E_{\mathrm{red}} R_{x}^{2})$ are the dimensionless speed, material and load parameters, $\eta_{0}$ (Pa s) is the dynamic viscosity at ambient pressure, $u_{\mathrm{roll}}$ (m/s) the mean surface velocity, $\alpha_{p}$ (1/Pa) the pressure-viscosity coefficient, $F$ (N) the load, $E_{\mathrm{red}}$ (Pa) the reduced elastic modulus, $R_{x}$ (m) the reduced radius in rolling direction and $k$ (dimensionless) the ellipticity ratio [2]. The exponents in Eq. (1) rank the influences. Speed and viscosity act together through $(\eta_{0} u_{\mathrm{roll}})^{0.67}$, the pressure-viscosity coefficient through $\alpha_{p}^{0.53}$ and the load only through $F^{-0.067}$ [8], so that a tenfold load lowers the fully flooded film by about 14 %.

These films are thin compared with the geometry around them. Fischer measured central films of 0.01 to 0.25 µm on a ball-on-disc tribometer [2], Shetty measured about 0.2 to 0.78 µm in a 6209 bearing under 513 N axial load [6], and Schaeffler's EHL simulations give about 0.34 to 1.8 µm for rolling speeds of 1 to 10 m/s under fully flooded conditions [5]. Full separation of the surfaces requires a ratio of film thickness to composite roughness of at least 3 [2]. The pressures that carry the load are far larger: the static load rating of a ball bearing corresponds to a Hertzian pressure of 4200 N/mm² [9], Schaeffler's bearing load cases reach 1206 to 2904 MPa [5], and Fischer's glass-disc experiments run at 700 MPa [3].

The contact type depends on the bearing type. Balls touch the raceways in point contacts with an elliptical contact area of semi-axes $a$ and $b$, and rollers touch them in line contacts with a rectangular area, which makes roller bearings stiffer than ball bearings [9]. The Schaeffler Technical Pocket Guide lists deep groove, self-aligning, angular contact, four point contact and axial ball bearings, and cylindrical, needle, tapered, barrel, spherical and toroidal roller bearings [9]. The deep groove ball bearing is suited to high and very high speeds because of its very low frictional torque, and its groove radii are about $0.52 D_{w}$ at the inner ring and $0.53 D_{w}$ at the outer ring, with $D_{w}$ the ball diameter [9]. The self-aligning ball bearing is the exception among ball bearings: its outer raceway has a curved form like those of barrel and spherical roller bearings, and its Hertzian pressure limit at the static load rating is 4600 N/mm², against 4200 N/mm² for other ball bearings and 4000 N/mm² for roller bearings [9]. Our study concerns the deep groove ball bearing and its close conformity.

## 1.3 Starvation and the inlet meniscus

Equation (1) assumes an inlet filled with oil far upstream of the contact. With a limited amount of oil, the hydrodynamic pressure can only build up from the meniscus onwards, where the oil films on the two surfaces meet and fill the gap [2]. The pressure then starts with a non-zero gradient close to the Hertzian contact, and a smaller meniscus distance gives a steeper gradient and a thinner film [2]. Zhang's coupled simulations show the same: without a meniscus the pressure rises from far upstream with a near-zero gradient, and with a meniscus it starts only behind it [7].

Hamrock and Dowson turned this into a formula by shortening the inlet of numerical EHL solutions step by step [2]. They defined a critical meniscus distance below which the film is reduced [2]:

$$m^{*} = \left[1 + 3.06 \left(h_{\mathrm{c,ff}} R_{x} / a^{2}\right)^{0.58}\right] a \qquad (2)$$

and the starved central film thickness

$$h_{\mathrm{c,s}} = h_{\mathrm{c,ff}} \left((m - a)/(m^{*} - a)\right)^{0.29} \quad \text{for } m \le m^{*}, \qquad h_{\mathrm{c,s}} = h_{\mathrm{c,ff}} \quad \text{for } m > m^{*} \qquad (3)$$

where $h_{\mathrm{c,s}}$ (m) is the starved central film thickness, $m$ (m) the meniscus distance from the contact centre and $a$ (m) the Hertzian semi-axis in rolling direction [2]. Equations (2) and (3) define three levels of starvation: fully flooded for $m > m^{*}$, mild for $a < m \le m^{*}$, and severe when the meniscus reaches the contact edge at $m = a$, where the film settles at a limiting thickness whose governing parameters are still unclear [2]. For the conditions in Zhang's simulations, $m^{*}$ lies between $1.38a$ and $1.58a$ [1]. Equation (3) needs $m$ as an input, but $m$ cannot be measured in a running bearing and only optically through a glass disc on a tribometer [2]. Nogi therefore calls the usability of the formula limited as long as the inlet distance is unknown [8], and predicting $m$ is the central task of the computational fluid dynamics (CFD) studies reviewed below.

The distance alone does not describe the meniscus. Equation (3) assumes a straight meniscus across the track, whereas the simulated meniscus is concave, so the pressure at the contact sides starts upstream of $m$ and the starved Hamrock and Dowson equation underestimates the film [7]. Zhang concludes that the difference between his results and Fischer's emphasises the importance of the meniscus shape [7]. Under mild starvation the contact sides stay fully flooded while the centre line loses about 62 nm, or 37 %; under severe starvation the meniscus turns convex and the starved zone spreads to the sides [7]. Fischer identifies a related shape quantity, the oil band meniscus position $m_{\mathrm{band}}$ where the side bands fill the gap between ball and track, and shows that it sets the whole inlet meniscus boundary [3].

The consequences reach beyond film thickness. Schaeffler's EHL simulations with a prescribed dimensionless meniscus distance $x_{\mathrm{min}}$ show that film thickness and rolling friction both change with the meniscus distance, and that friction falls more strongly [5]. At 10 m/s the central film stays near 1.8 µm down to $x_{\mathrm{min}} \approx -3$ and collapses below $x_{\mathrm{min}} \approx -2$, while the rolling resistance already halves from about 0.8 N at $x_{\mathrm{min}} = -10$ to about 0.4 N at $x_{\mathrm{min}} = -2$ [5]. A bearing model that predicts friction under starvation therefore needs the meniscus distance before the film itself responds.

## 1.4 Displacement, replenishment and the capillary number

The meniscus distance results from a balance between the oil each rolling element displaces and the oil that flows back before the next one [2]. As summarised by Fischer, Jacod et al. distinguish out-of-contact replenishment (OCR), in which surface tension draws displaced oil back to the track centre between two over-rollings, from close-to-contact replenishment (CCR), in which capillary forces hold oil near the contact because the gap is small [2]. Because the time between contacts in a bearing is short, CCR dominates the supply in most cases, and its result is quantified by the meniscus distance [2]. Zhang and Cen and Lugt go further and describe replenishment on the track between the balls as negligible [1,4], and Shetty attributes contact replenishment in bearings to capillary action around the ball and groove [6].

The flow around the contact takes one of two forms. In state I the oil encloses the contact and the track centre stays wetted; with increasing speed or viscosity the flow changes to state II, a butterfly shape with two separate oil bands and a concave inlet meniscus [3]. Nogi explains the mechanism from the side bands: at higher capillary numbers they move away from the track centre, less oil reaches the inlet and the inlet distance decreases, which he calls a main cause of starvation in point contacts [8]. Chen et al. observed the same sequence inside a real ball bearing, from single tail flow at 50 rpm to butterfly flow at 100 rpm and tunnel flow at 200 rpm [11].

Hydrodynamic pressure displaces the oil and surface tension brings it back. In bearing simulations, Chen et al. found that the pressure gradient of the Sommerfeld pressures pushes the inlet meniscus out of the high-pressure zone, so that the oil layer migrates out of the rolling track [12], and Zhang reports that the pressure difference at the inlet accelerates the oil there [7]. Fischer, Zhang, Nogi and Chen et al. describe this competition with one dimensionless group, the capillary number [3,7,8,12]:

$$\mathrm{Ca} = \eta\, u / \sigma_{\mathrm{oil,air}} \qquad (4)$$

where $\eta$ (Pa s) is the dynamic viscosity of the oil, $u$ (m/s) the rolling speed and $\sigma_{\mathrm{oil,air}}$ (N/m) the surface tension between oil and air. Equation (4) weighs viscous against surface tension forces, and for $\mathrm{Ca} < 1$, the range of all studies cited here, surface tension dominates [3]. The meniscus distance decreases as Ca increases, that is with higher speed and viscosity and with lower surface tension [2].

Using Ca as a similarity number requires proof that the flow depends on the group and not on its members separately. Fischer supplied this proof for the ball-on-plane geometry: doubling the speed, doubling the viscosity or halving the surface tension each moved the flow from state I to state II, and at a constant $\mathrm{Ca} = 0.1734$ all three gave the same flow pattern and the same meniscus distance [2,3]. Chen et al. found that the flow pattern transitions in a bearing follow the contour lines of Ca [12], and that on a ball-on-disc contact the replenishment ratio falls exponentially with Ca [13]. The similarity has not been shown for a conforming groove, and Schaeffler's review of Fischer's work notes that the contact width was never varied, which leaves open whether his results transfer to other contacts [10].

## 1.5 Influencing parameters as reported by each author

The authors agree that Ca, the oil amount and the wettability control the meniscus. They differ in how they express the last two and in the role they give to load and film thickness. Fischer condensed 46 CFD cases into an approximation for the meniscus distance under mild starvation [2]:

$$m_{\mathrm{CFD}} = 1.447\, e^{-2.406\, \mathrm{Ca}^{0.719}} \cos(\theta)^{-0.251} \left((V_{\mathrm{oil}}/L_{\mathrm{track}}) \cdot 10^{-6}\right)^{0.412} \qquad (5)$$

where $m_{\mathrm{CFD}}$ (mm) is the meniscus distance, $\theta$ (°) the static contact angle between oil and surface and $V_{\mathrm{oil}}/L_{\mathrm{track}}$ (µl/mm) the oil volume per track length, valid for $m_{\mathrm{CFD}} > a$ and fitted with $R^{2} = 95.83$ % [2]. Zhang uses an earlier fit by Fischer et al. of the same form with the coefficients 4.533, $-2.571$, 0.384, $-0.249$ and 0.446 [7]. Equation (5) is the approximation we intend to re-derive for the real bearing geometry.

Wettability enters through the contact angle $\theta$. A larger contact angle raises the oil bands, shifts $m_{\mathrm{band}}$ upstream and increases $m$, but the effect is minor for $\theta \le 55°$ and pronounced only above it [3]. Fischer also derived a flow state index $\mathrm{FS} = \mathrm{Ca}^{2.1} \cos\theta$ with the transition from state I to state II at $\mathrm{FS} = 0.0058$ for an oil volume of 3.48 µl [3]. Zhang builds $\theta$ into the inlet side bands, whose radius and height follow from the contact angle and the oil volume factor, and notes that the correlation between contact angle and film thickness is still open [7]. The contact angles used span 1° in Chen's bearing simulations, chosen to remove wettability as a variable [14], 8° measured for polyalphaolefin (PAO) oil on glass [3], 11° for PAO on steel as Fischer's reference [2], 25° in Zhang's simulations [1] and up to 66° in Fischer's parameter study [3]. Cann's starvation degree and Nogi's meniscus formula contain no contact angle [2].

The oil amount appears in four forms. Fischer uses the oil volume per track length in µl/mm, because this makes Eq. (5) applicable to systems with different distances between contacts and because a volume, unlike an oil film height, can be estimated from the applied lubricant [2,3]. Zhang uses the cross-section area of the inlet side bands [1], Nogi and Cann an initial film thickness equal to the applied volume divided by track width and length [8], and Chen et al. an even oil layer of 200 µm [14]. In the models of Fischer, Nogi and Cann more oil delays starvation, and Fischer shows that the gain in $m$ saturates because side spreading limits the height of the oil bands [3].

Load and film thickness are where the sources contradict each other. Fischer omitted both from Eq. (5): the film thickness because the flow through the contact is negligible against the total oil flow, and the load because in Nogi's formula it acts only through $F^{0.004}$ [2]. His CFD model accordingly uses a constant gap of 2.0 µm, above measured films of 0.1 to 1.0 µm [3]. Zhang's load study contradicts this with a meniscus distance three times larger at the lower load, and Schaeffler concluded that load has a relevant influence on starvation and must be taken into account [10]. Load also sets the contact width, which the meniscus literature expresses through the semi-axis $a$ in rolling direction [2] and Cen and Lugt through the semi-width $b$ orthogonal to it [4].

## 1.6 Experimental evidence on meniscus and starved film

Experiments on single contacts established the link between oil supply and starvation on which these models rely. Cann, Damiens and Lubrecht identified four primary factors, the oil volume, the contact dimensions, the viscosity and the speed, and combined them into a starvation degree [15]:

$$\mathrm{SD} = \eta_{0}\, u\, a / (\sigma\, h_{\mathrm{oil}}) = \mathrm{Ca}\, a / h_{\mathrm{oil}} \qquad (6)$$

where $h_{\mathrm{oil}}$ (m) is the oil layer height on the track. Their measurements gave $h_{\mathrm{c}}/h_{\mathrm{c,ff}} = 1$ for $\mathrm{SD} < 1.5$ and $h_{\mathrm{c}}/h_{\mathrm{c,ff}} = (1.5/\mathrm{SD})^{1.67}$ above it, with replenishment treated as local to the contact [15]. Equation (6) thus combines the capillary number of Eq. (4) with contact size and oil amount. Nogi computed the inlet meniscus from a nonuniform inlet film with side bands and confirmed on a ball-on-disc rig that the film reduction follows the dimensionless inlet distance of Eq. (3) [8].

Optical measurements are the only direct check of the CFD meniscus. Fischer's simulated meniscus distance was 1.06 mm at $\mathrm{Ca} = 0.18$, about 5 % above the measured value, and 13 % above it at $\mathrm{Ca} = 0.09$ [3]. Equation (5) matches the measurements up to $\mathrm{Ca} = 0.19$ but deviates by 28.35 % at 0.23 µl/mm and by 50.45 % at 0.10 µl/mm at $\mathrm{Ca} = 0.35$, which Fischer attributes to shear heating in the inlet, centrifugal forces and spin that his isothermal model does not contain [2,3]. Chen et al. reconstructed the oil film around a ball-on-disc contact from fluorescence and saw the inlet meniscus approach the contact centre as speed rose, until at 1 m/s the inlet and outlet menisci met and split the reservoir [13]. They report this trend but no values of the meniscus distance.

Measurements in bearings show that the single-contact picture is incomplete. Cen and Lugt found that the starved film in a grease-lubricated bearing relates to speed, viscosity and contact size differently from a single contact [4]. Shetty found the film after churning independent of the initial grease quantity, which suggests that it is set by the lubricant flow around the contacts [6]. Chen et al. showed that most of the oil adhering to the bearing components never takes part in lubricating the contacts, and that the oil layer along the rolling track decays more strongly as Ca increases [11]. Schaeffler's Brno rig is meant to close this gap between tribometer and bearing: a steel ball runs against a glass ring with a groove, so that the oil distribution in front of a conforming contact can be recorded by fluorescence and compared with CFD [10].

## 1.7 CFD approaches to the oil flow around the contact

Three groups have simulated the two-phase flow of oil and air around a rolling point contact, and they differ in each modelling choice that matters for the meniscus (Table 1). All three solve the continuity and Navier-Stokes equations with the volume of fluid (VOF) method, a surface tension force from the interface curvature and a contact angle at the walls, for laminar and isothermal flow [3,7,14]. The VOF method is the common choice in bearing CFD because it captures the interface between oil and air [16].

**Table 1.** Simulation set-ups of the three CFD studies of the oil flow around a rolling point contact.

| | Fischer [2,3] | Zhang [1,7] | Chen et al. [12,14] |
|---|---|---|---|
| Geometry | ball over a plane with a curved groove 0.1 mm deep and 3.6 mm wide, half model | deformable ball on a rigid plane, domain 2a by 2a | 1/18 sector of a ball bearing with ball, cage and rings |
| Gap in the contact | constant 2.0 µm, rigid | from elastic deformation under 47 N | constant 10 µm, rigid |
| Oil input | oil volume, 1.27 to 10.6 µl | two side bands at the inlet | even layer of 200 µm |
| Replenishment covered | CCR and OCR (cyclic boundaries) | CCR only | whole bearing |
| Contact angle | 8° to 66° | 25° | 1° |
| Solver and interface | OpenFOAM, geometric VOF (isoAdvector) | OpenFOAM, isoAdvector, Roelands viscosity | ANSYS Fluent, VOF with CICSAM scheme |
| Cells | 186,588 (grid index 2.4 %) | 140 × 12 × 140 | 364,704 |
| Output | $m$, flow state, Eq. (5) | $m$, pressure, film, deformation | flow patterns, oil volume |

Fischer's model is a meniscus model. It keeps the gap at 2.0 µm because a smaller gap degraded mesh quality and stability, uses cyclic boundaries so that the outlet of one contact feeds the inlet of the next, applies a geometric VOF scheme for a sharp interface, and reads $m$ from the cells with at least 99 % oil, with a discretisation error of 2.4 % [3]. Zhang's model couples the same two-phase flow with the elastic deformation of the ball and a load balance, so it predicts film thickness and pressure under mild and severe starvation [7]. The price is a domain of only $2a$ by $2a$ with prescribed side bands, because coupling Fischer's larger domain with the deformation model would require a huge simulation time [7]. Chen et al. model a whole bearing sector in Fluent with a Courant-controlled time step [12], and with a 10 µm gap and a 1° contact angle they resolve the oil distribution in the bearing, not the inlet meniscus [14].

None of the three set-ups reproduces a conforming bearing contact at the scale of the meniscus. Fischer and Zhang replace the raceway groove with a plane, and Chen et al. keep the groove but widen the gap to 10 µm and report no meniscus distance [13,14]. Two recent reviews describe the same trade-off between realism and cost. Sadeghi et al. regard multiphase CFD as necessary to predict starvation but find more precise interface schemes impractical for whole bearings because of their run time [16], and Zhao et al. find the finite volume method suited to continuous oil films at medium and high speeds [17]. We found no run time or time step reported for either meniscus model, so the effort of a parameter study in a real geometry has to be established in this work.

## 1.8 The geometric discrepancy between ball-on-disc models and a real bearing

The capillary forces that return oil to the track act in the gap beside the contact, so the height of that gap is a first-order input to the meniscus. The Schaeffler concept request states that the real geometry should be used because capillary forces depend on the contact geometry, and that the gap should take realistic values because the capillary forces change with it [10]. Fischer's own explanation of the Ca trend uses the same argument: at higher Ca the side bands are pushed outwards, and because the gap between ball and track grows in the transverse direction, the oil band meniscus moves downstream and the inlet meniscus moves closer to the contact [3].

For a rigid ball of radius $R_{\mathrm{b}}$ in a groove of radius $R_{\mathrm{g}}$, the transverse gap at a distance $z$ from the contact centre is, to first order:

$$h(z) \approx (z^{2}/2) \left(1/R_{\mathrm{b}} - 1/R_{\mathrm{g}}\right) \qquad (7)$$

where $h$ (m) is the gap height and $1/R_{\mathrm{g}} = 0$ for a flat plane. Equation (7) is our own geometric estimate, not a result of the sources. For the ball of Fischer and Zhang, $R_{\mathrm{b}} = 9.525$ mm [1,3], it gives about 52 µm at $z = 1$ mm on a flat plane. Fischer's groove, 0.1 mm deep over 3.6 mm and therefore of radius about 16.25 mm, gives about 22 µm. The Brno rig uses a groove radius of 13.2 mm with ball diameters of 25.4, 24.0 and 22.8 mm, that is conformities of 0.52, 0.55 and 0.58 [10]. For these, Eq. (7) gives 1.5, 3.8 and 6.0 µm, and Schaeffler's contact calculation with elastic deformation gives 1.2, 4 and 9 µm at 1 mm [10]. Fig. 1 compares the profiles.

![Fig. 1. Rigid transverse gap beside a point contact from Eq. (7) for a 9.525 mm ball on a flat plane and in Fischer's groove, and for the three Brno conformities, with the gaps at 1 mm from Schaeffler's elastic contact calculation marked [10].](fig1_gap_profiles.png)

At a conformity of 0.52, the capillary gap that holds the side bands is 15 to 40 times narrower than in the ball-on-plane models, and even at 0.58 it is 2.4 to 6 times narrower, over the whole region in which $m_{\mathrm{band}}$ forms. Two consequences follow for the meniscus. First, the oil band meniscus position, which Fischer identifies as the origin of the inlet meniscus [3], forms where the side bands fill the gap, and in a narrower gap this position is expected to differ from the one on which Eq. (5) was fitted. Second, the Brno contacts are strongly elliptical, with semi-axes of about 555 µm and 60.5 to 135.6 µm for loads of 12.5 to 71 N [10], while Fischer's ball-on-glass contact is circular [3]. Fischer cites Nogi et al. for the finding that contact ellipticity affects oil displacement and the meniscus distance, and he expects the contact geometry to shift the flow state transition [3].

The film thickness follows the meniscus through Eq. (3), and near $m = a$ Zhang finds the film profile sensitive to even a small error in the meniscus [7]. Fischer's fixed 2.0 µm gap is about 3 to 10 times the films Shetty measured in a 6209 bearing [6], so the model cannot feed a change of film thickness back into the flow, while Zhang's load study indicates that the load, which sets contact size and film, does move the meniscus [10]. Because a conforming contact changes both the gap beside the contact and the contact width with load, we expect the load dependence that Fischer excluded to be larger, not smaller, in the real bearing.

## 1.9 Base oil instead of grease

Zhang's dissertation extends the starved oil film model to grease: it treats the thickener as a porous medium, predicts a thickener-rich layer on the surfaces, computes the bled oil volume during over-rolling with a porous multiphase bleeding model and superposes layer and oil film [7]. We do not follow this route, for three reasons taken from the sources.

First, the grease-specific inputs cannot be obtained for a real bearing. Zhang states that measuring the bled oil volume in grease-lubricated rolling contacts is challenging on tribometers and nearly impossible in practical applications [7]. His porous-medium model adds thickener parameters such as fibre volume fraction and fibre radius [7], which are specific to a grease and unknown for the Schaeffler test bearings. He also points to the chaotic behaviour of grease lubrication with local film breakdowns [7], and Fischer reports high scatter of grease films at low and high rolling speeds [18].

Second, the film in the bleeding phase, in which most bearings run because they are not relubricated [2], is carried by the oil. A hydrodynamic film can only be built up by the bled oil, and starvation occurs when the contact is not supplied with enough of it [2]. Bled oil has lubricant properties similar to those of the base oil, so the replenishment mechanisms of base oil can be transferred to bled oil [3], and for bled and base oils of similar viscosity Fischer found no higher film for the bled oil [18]. In Schaeffler's tests, a grease-filled 6207 bearing in the bleeding phase at 4000 rpm ran at a frictional torque of about 1 N cm, similar to the oil-starved bearing [5].

Third, the quantity we vary is the one a grease model would have to deliver. Zhang's grease model ends by passing a bled oil volume to the starved oil film equations [7], and Shetty's measurements indicate that after churning the film is set by the lubricant flow around the contacts rather than by the amount of grease [6]. By prescribing the oil volume directly, in the µl/mm of Eq. (5), we study the part of the problem common to oil and grease lubrication and leave the thickener layer, which Fischer and Zhang add by superposition [2,7], outside the scope.

## 1.10 Research gap, objectives and structure

The review leaves a gap that the literature itself names. The only approximation for the meniscus distance from Ca, contact angle and oil volume, Eq. (5), was derived for a ball on a shallowly grooved plane with a fixed 2 µm gap, without varying contact width or load [2,10]. The only model that couples meniscus and film thickness works in a $2a$ by $2a$ window on a plane [7], and the bearing simulations do not resolve the meniscus [14]. At the same time, the capillary gap of a conforming ball-groove contact is up to about 40 times narrower than in these models (Fig. 1), and the two ball-on-disc studies disagree on whether load moves the meniscus [2,10]. None of the works reviewed here reports the meniscus distance, its shape and the oil distribution for a conforming ball-groove contact as functions of Ca, wettability, surface tension, oil volume and load.

This thesis addresses that gap with CFD simulations of the oil flow around a single ball-groove contact of the Brno geometry, using base oil and a prescribed oil volume. The objectives are:

1. to reproduce Fischer's ball-on-plane case as a reference for the solver and the meniscus criterion, so that later differences can be attributed to the geometry and not to the numerical method;
2. to test whether the flow in the conforming groove is similar at constant Ca, by varying speed, viscosity and surface tension individually as Fischer did for the plane;
3. to determine the meniscus distance, the oil band meniscus position and the meniscus shape in the Brno geometry as functions of Ca, contact angle (including the extremes of 1° and 66° found in the literature) and oil volume per track length;
4. to quantify the effect of load through the contact width and the gap, which Fischer's approximation excludes;
5. to re-derive an approximation of the form of Eq. (5) for the real contact and to assess, through Eq. (3), how the corrected meniscus distance changes the predicted starved film thickness.

The thesis follows the order of these objectives: after the governing equations and the numerical method, the reference case (objective 1) precedes the similarity test (objective 2), the parameter study (objectives 3 and 4) and the derived approximation (objective 5).

MISSING INFORMATION NEEDED: which of the three Brno conformities (0.52, 0.55 or 0.58) and which load form our baseline case. The Brno slide labels "Test 3" as 12.5 N at conformity 0.58, while its table lists 12.5 N at conformity 0.52 and 71 N at 0.58 [10]. The final chapter numbering is also needed to complete the roadmap.

## References

[1] S. Zhang, G. Jacobs, S. Vafaei, S. von Goeldel, F. König, CFD investigation of starvation behaviors in a grease lubricated EHL rolling contact, Forsch. Ingenieurwes. (2023). doi:10.1007/s10010-023-00633-2

[2] D. Fischer, Einflüsse durch Grundöl und Verdicker auf den Schmierfilmaufbau in fettgeschmierten Wälzkontakten, Dissertation, RWTH Aachen University, Verlag Mainz, Aachen, 2023.

[3] D. Fischer, S. von Goeldel, G. Jacobs, A. Stratmann, Numerical investigation of effects on replenishment in rolling point contacts using CFD simulations, Tribol. Int. 157 (2021) 106858. doi:10.1016/j.triboint.2021.106858

[4] H. Cen, P.M. Lugt, Replenishment of the EHL contacts in a grease lubricated ball bearing, Tribol. Int. 146 (2020) 106064. doi:10.1016/j.triboint.2019.106064

[5] M. Plogmann, B. Jakob, P. Roedel, K. Juckelandt, Rolling bearing friction and film thickness for greased bearings: measurements and simulation, presentation, Leeds-Lyon Symposium on Tribology, Schaeffler Technologies AG & Co. KG, September 2026 (unpublished).

[6] P. Shetty, On the film thickness in grease lubricated deep groove ball bearings, PhD thesis, University of Twente, 2024. doi:10.3990/1.9789036561679

[7] S. Zhang, Calculation of the lubricating film thickness in grease-lubricated rolling contacts, Dissertation, RWTH Aachen University, 2024.

[8] T. Nogi, An analysis of starved EHL point contacts with reflow, Tribol. Online 10 (2015) 64–75. doi:10.2474/trol.10.64

[9] Schaeffler Technologies AG & Co. KG, Technical Pocket Guide STT, Herzogenaurach, edition March 2025.

[10] Schaeffler Technologies AG & Co. KG, Concept request: evaluation of the influence of bearing size and contact type on starvation, internal presentation, 21 May 2026 (unpublished).

[11] H. Chen, W. Wang, H. Liang, X. Ge, Observation of the oil flow in a ball bearing with a novel experiment method and simulation, Tribol. Int. 174 (2022) 107731. doi:10.1016/j.triboint.2022.107731

[12] H. Chen, W. Wang, Z. Zhao, H. Liang, Evolution and flow maps of the oil layer in successive rolling point contact systems: bearing as a case, Phys. Fluids 34 (2022) 032110. doi:10.1063/5.0084464

[13] H. Chen, W. Wang, X. Ge, H. Liang, A quantitative experimental study of oil transport around a rolling point contact zone using pixel-dependent fluorescence method, Tribol. Int. 200 (2024) 110138. doi:10.1016/j.triboint.2024.110138

[14] H. Chen, H. Liang, W. Wang, S. Zhang, Investigation on the oil transfer behaviors and the air-oil interfacial flow patterns in a ball bearing under different capillary conditions, Friction 11 (2023) 228–245. doi:10.1007/s40544-021-0592-3

[15] P.M.E. Cann, B. Damiens, A.A. Lubrecht, The transition between fully flooded and starved regimes in EHL, Tribol. Int. 37 (2004) 859–864. doi:10.1016/j.triboint.2004.05.005

[16] F. Sadeghi, U. Arya, S. Aamer, A. Meinel, A review of computational fluid dynamics approaches used to investigate lubrication of rolling element bearings, J. Tribol. 146 (2024) 100801. doi:10.1115/1.4065663

[17] R. Zhao, P. Zhou, J. Zhong, D. Yang, J. Ling, A comparative investigation of CFD approaches for oil-air two-phase flow in high-speed lubricated rolling bearings, Machines 13 (2025) 678. doi:10.3390/machines13080678

[18] D. Fischer, G. Jacobs, A. Stratmann, G. Burghardt, Effect of base oil type in grease composition on the lubricating film formation in EHD contacts, Lubricants 6 (2018) 32. doi:10.3390/lubricants6020032
