import streamlit as st
import pandas as pd
from datetime import date


def create_pdf_report(lines):
    """Build a basic PDF document without requiring an extra package."""
    pages = []
    current_page = []
    for line in lines:
        text = str(line)
        while len(text) > 88:
            split_at = text.rfind(" ", 0, 89)
            if split_at < 1:
                split_at = 88
            current_page.append(text[:split_at])
            text = text[split_at:].lstrip()
        current_page.append(text)
        if len(current_page) >= 48:
            pages.append(current_page)
            current_page = []
    if current_page or not pages:
        pages.append(current_page)

    page_count = len(pages)
    font_id = 3 + page_count * 2
    objects = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: f"<< /Type /Pages /Kids [{' '.join(f'{3 + i * 2} 0 R' for i in range(page_count))}] /Count {page_count} >>".encode("ascii"),
        font_id: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    }
    for index, page in enumerate(pages):
        page_id = 3 + index * 2
        content_id = page_id + 1
        commands = ["BT", "/F1 10 Tf", "50 750 Td", "14 TL"]
        for line in page:
            safe_line = line.encode("cp1252", errors="replace").decode("cp1252")
            safe_line = safe_line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            commands.append(f"({safe_line}) Tj T*")
        commands.append("ET")
        stream = "\n".join(commands).encode("cp1252", errors="replace")
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        ).encode("ascii")
        objects[content_id] = f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for object_id in range(1, font_id + 1):
        offsets.append(len(pdf))
        pdf.extend(f"{object_id} 0 obj\n".encode("ascii"))
        pdf.extend(objects[object_id])
        pdf.extend(b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {font_id + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer\n<< /Size {font_id + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF".encode("ascii"))
    return bytes(pdf)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Water Quality Assessment System",
    page_icon="💧",
    layout="wide"
)

st.title("💧 Water Quality Assessment & Treatment Advisor")
st.caption("Water Quality Monitoring | Laboratory Decision Support System")


# =========================================================
# 2. WATER QUALITY SCREENING LIMITS
# =========================================================

LIMITS = {

    "pH": {
        "unit": "",
        "min": 6.5,
        "max": 8.5,
        "limit": "6.5–8.5"
    },

    "Turbidity": {
        "unit": "NTU",
        "min": None,
        "max": 5,
        "limit": "≤ 5"
    },

    "TDS": {
        "unit": "mg/L",
        "min": None,
        "max": 1000,
        "limit": "≤ 1000"
    },

    "Total Hardness": {
        "unit": "mg/L",
        "min": None,
        "max": 500,
        "limit": "≤ 500"
    },

    "Chloride": {
        "unit": "mg/L",
        "min": None,
        "max": 250,
        "limit": "≤ 250"
    },

    "Nitrate": {
        "unit": "mg/L",
        "min": None,
        "max": 50,
        "limit": "≤ 50"
    },

    "Nitrite": {
        "unit": "mg/L",
        "min": None,
        "max": 3,
        "limit": "≤ 3"
    },

    "Fluoride": {
        "unit": "mg/L",
        "min": None,
        "max": 1.5,
        "limit": "≤ 1.5"
    },

    "Arsenic": {
        "unit": "µg/L",
        "min": None,
        "max": 50,
        "limit": "≤ 50"
    },

    "Iron": {
        "unit": "mg/L",
        "min": None,
        "max": 0.3,
        "limit": "≤ 0.3"
    },

    "Manganese": {
        "unit": "mg/L",
        "min": None,
        "max": 0.5,
        "limit": "≤ 0.5"
    },

    "Sulphate": {
        "unit": "mg/L",
        "min": None,
        "max": 250,
        "limit": "≤ 250"
    },

    "Colour": {
        "unit": "TCU",
        "min": None,
        "max": 15,
        "limit": "≤ 15"
    },

    "Residual Chlorine": {
        "unit": "mg/L",
        "min": 0.2,
        "max": 0.5,
        "limit": "0.2–0.5"
    },

    "Calcium": {
        "unit": "mg/L",
        "min": None,
        "max": 200,
        "limit": "≤ 200"
    },

    "Magnesium": {
        "unit": "mg/L",
        "min": None,
        "max": 150,
        "limit": "≤ 150"
    },

    "Sodium": {
        "unit": "mg/L",
        "min": None,
        "max": 200,
        "limit": "≤ 200"
    },

    "Potassium": {
        "unit": "mg/L",
        "min": None,
        "max": 12,
        "limit": "≤ 12"
    },

    # Trace metals: WHO drinking-water guideline values.
    # Confirm the currently applicable Pakistan/PHED standard before regulatory use.
    "Lead": {
        "unit": "µg/L",
        "min": None,
        "max": 10,
        "limit": "≤ 10 (WHO provisional)"
    },

    "Cadmium": {
        "unit": "µg/L",
        "min": None,
        "max": 3,
        "limit": "≤ 3"
    },

    "Nickel": {
        "unit": "µg/L",
        "min": None,
        "max": 70,
        "limit": "≤ 70"
    },

    "Antimony": {
        "unit": "µg/L",
        "min": None,
        "max": 20,
        "limit": "≤ 20"
    }
}


# These parameters are recorded for water chemistry.
# They are NOT independently classified as pass/fail.

INFORMATIONAL_PARAMETERS = {
    "Electrical Conductivity": "µS/cm",
    # Cobalt is recorded, but is not assigned a WHO drinking-water
    # guideline value here; do not generate an unsupported pass/fail result.
    "Cobalt": "µg/L"
}


# =========================================================
# 3. PARAMETER STATUS FUNCTION
# =========================================================

def parameter_status(name, value):

    if value is None:
        return "Not Tested"

    if name not in LIMITS:
        return "Informational Only"

    limits = LIMITS[name]

    if limits["min"] is not None:
        if value < limits["min"]:
            return "Fail"

    if limits["max"] is not None:
        if value > limits["max"]:
            return "Fail"

    return "Pass"


# =========================================================
# 4. TREATMENT RECOMMENDATION ENGINE
# =========================================================

def treatment_advice(values, microbes):

    failed = {
        name: value
        for name, value in values.items()
        if name in LIMITS
        and value is not None
        and parameter_status(name, value) == "Fail"
    }

    advice = []

    # MICROBIOLOGICAL CONTAMINATION

    if (
        microbes["E. coli"] == "Detected"
        or microbes["Total Coliform"] == "Detected"
    ):

        advice.append((
            "Microbiological Contamination",
            """
            Recommended treatment:

            1. Source protection and contamination investigation.
            2. Validated chlorination system.
            3. Adequate chlorine contact time.
            4. UV disinfection where appropriate.
            5. Storage tank cleaning and disinfection.
            6. Distribution pipeline inspection.

            Boil water before drinking until confirmatory
            microbiological testing establishes safety.
            """
        ))

    elif (
        microbes["E. coli"] == "Not Tested"
        or microbes["Total Coliform"] == "Not Tested"
    ):

        advice.append((
            "Microbiological Testing Required",
            """
            Conduct E. coli / thermotolerant coliform
            testing using an approved laboratory method.

            Potability cannot be confirmed without
            appropriate microbiological assessment.
            """
        ))

    # TURBIDITY

    if "Turbidity" in failed:

        advice.append((
            "High Turbidity",
            """
            Recommended treatment train:

            Raw water
                ↓
            Coagulation
                ↓
            Flocculation
                ↓
            Sedimentation
                ↓
            Rapid Sand Filtration
                ↓
            Disinfection
                ↓
            Treated Water

            Conduct jar testing to determine the
            optimum coagulant dose.
            """
        ))

    # TDS

    if "TDS" in failed:

        advice.append((
            "High Total Dissolved Solids",
            """
            Recommended technology:

            Reverse Osmosis (RO).

            Preliminary treatment:

            1. Raw water screening.
            2. Pretreatment filtration.
            3. Cartridge filtration.
            4. Antiscalant dosing where required.
            5. RO membrane treatment.
            6. Post-treatment remineralisation.

            Assess recovery, energy consumption,
            scaling and reject-water disposal.
            """
        ))

    # ARSENIC

    if "Arsenic" in failed:

        advice.append((
            "Arsenic Contamination",
            """
            Recommended technologies:

            1. Iron-based adsorption media.
            2. Arsenic-specific filtration.
            3. Coagulation and filtration.
            4. Reverse Osmosis where justified.

            Determine arsenic speciation and conduct
            treatability testing.

            Monitor spent media and sludge for
            safe disposal.
            """
        ))

    # FLUORIDE

    if "Fluoride" in failed:

        advice.append((
            "High Fluoride",
            """
            Recommended technologies:

            1. Activated Alumina.
            2. Nalgonda Technique.
            3. Reverse Osmosis.

            Assess pH, treatment efficiency,
            chemical residuals and sludge disposal.
            """
        ))

    # NITRATE AND NITRITE

    if "Nitrate" in failed or "Nitrite" in failed:

        advice.append((
            "High Nitrate / Nitrite",
            """
            Recommended technologies:

            1. Anion Exchange.
            2. Reverse Osmosis.

            Confirm whether laboratory results are
            reported as NO3 or NO3-N.

            Conventional sand filtration does not
            reliably remove nitrate.
            """
        ))

    # HARDNESS

    if "Total Hardness" in failed:

        advice.append((
            "High Total Hardness",
            """
            Recommended technologies:

            1. Ion Exchange Softening.
            2. Nanofiltration.
            3. Reverse Osmosis.

            Compare calcium and magnesium results
            with measured total hardness.

            Consider scaling and sodium constraints.
            """
        ))

    # IRON AND MANGANESE

    if "Iron" in failed or "Manganese" in failed:

        advice.append((
            "Iron / Manganese Removal",
            """
            Recommended treatment:

            1. Aeration or chemical oxidation.
            2. Contact tank.
            3. Pressure filtration.
            4. Catalytic filtration media.

            Determine appropriate media and
            operating conditions through testing.
            """
        ))

    # CHLORIDE AND SULPHATE

    if "Chloride" in failed or "Sulphate" in failed:

        advice.append((
            "High Chloride / Sulphate",
            """
            Recommended technologies:

            1. Reverse Osmosis.
            2. Appropriate ion exchange where applicable.

            Conduct complete ionic analysis
            before selecting treatment.
            """
        ))

    # pH

    if "pH" in failed:

        advice.append((
            "pH Correction",
            """
            Recommended treatment:

            1. Alkali dosing for low pH.
            2. Acid or CO2 dosing for high pH.
            3. Calcite contactor where appropriate.

            Assess scaling and corrosion potential
            before finalising the process.
            """
        ))

    # CHLORINE

    if "Residual Chlorine" in failed:

        advice.append((
            "Residual Chlorine Adjustment",
            """
            Review:

            1. Chlorine dosing rate.
            2. Chlorine demand.
            3. Contact time.
            4. Free chlorine residual.
            5. Distribution system condition.

            Follow the authority-approved
            operational chlorine target.
            """
        ))

    # COLOUR

    if "Colour" in failed:

        advice.append((
            "Colour Removal",
            """
            Recommended technologies:

            1. Coagulation and clarification.
            2. Sand filtration.
            3. Activated carbon where appropriate.

            Investigate the source of colour
            before selecting treatment.
            """
        ))

    # CALCIUM AND MAGNESIUM

    calcium = values.get("Calcium")
    magnesium = values.get("Magnesium")

    if calcium is not None or magnesium is not None:

        advice.append((
            "Calcium and Magnesium Interpretation",

            f"""
            Calcium: {calcium if calcium is not None else 'Not Tested'} mg/L

            Magnesium: {magnesium if magnesium is not None else 'Not Tested'} mg/L

            These minerals contribute to total hardness.

            Recommendations:

            1. Compare calcium and magnesium with
               measured total hardness.

            2. Evaluate scaling potential.

            3. Consider ion exchange softening
               if hardness reduction is required.

            4. Consider nanofiltration or RO
               where justified.

            Results are assessed against the configured
            maximum screening limits.
            """
        ))

    # SODIUM AND POTASSIUM

    sodium = values.get("Sodium")
    potassium = values.get("Potassium")

    if sodium is not None or potassium is not None:

        advice.append((
            "Sodium and Potassium Interpretation",

            f"""
            Sodium: {sodium if sodium is not None else 'Not Tested'} mg/L

            Potassium: {potassium if potassium is not None else 'Not Tested'} mg/L

            Recommendations:

            1. Interpret sodium alongside TDS,
               conductivity and chloride.

            2. Investigate possible saline intrusion
               where relevant.

            3. Evaluate irrigation suitability
               separately where required.

            4. Consider RO if dissolved salts
               require removal.

            Results are assessed against the configured
            maximum screening limits.
            """
        ))

    # TRACE METALS
    if "Lead" in failed:
        advice.append((
            "Lead Contamination",
            """
            Lead is a priority chemical hazard. Do not rely on conventional
            filtration or chlorination to remove dissolved lead.

            Recommended actions:
            1. Confirm the result using an accredited laboratory and an
               appropriate trace-metal method.
            2. Investigate plumbing, service connections, solder, fittings
               and corrosion as possible sources.
            3. Apply corrosion-control measures under competent engineering
               supervision where plumbing is contributing lead.
            4. Consider validated adsorption/ion-exchange media or reverse
               osmosis for the specific water chemistry.
            5. Verify treated-water lead concentrations and manage spent media.

            Use an alternative verified safe drinking-water source until
            the contamination is controlled.
            """
        ))

    if "Cadmium" in failed:
        advice.append((
            "Cadmium Contamination",
            """
            Recommended options, subject to treatability testing:
            1. Identify and control industrial, landfill or geological sources.
            2. Evaluate ion exchange or specialized adsorption media.
            3. Consider reverse osmosis where appropriate.
            4. Monitor pH, competing ions, treatment residuals and spent-media
               or reject-water disposal.
            5. Confirm performance with repeat laboratory analysis.
            """
        ))

    if "Nickel" in failed:
        advice.append((
            "Nickel Contamination",
            """
            Recommended actions:
            1. Investigate geological sources, industrial discharges and
               corrosion of nickel-containing components.
            2. Evaluate ion exchange, suitable adsorption media or reverse
               osmosis based on pH and competing ions.
            3. If plumbing is suspected, investigate fittings and source-water
               stagnation/contact time.
            4. Conduct pilot/treatability testing and verify final-water results.
            """
        ))

    if "Antimony" in failed:
        advice.append((
            "Antimony Contamination",
            """
            Recommended actions:
            1. Investigate plumbing, fittings and materials in contact with water;
               source control/product replacement may be important.
            2. Do not assume conventional coagulation, sedimentation or sand
               filtration will reliably remove antimony.
            3. Consider an alternative source or a specifically validated
               adsorption, ion-exchange or membrane process only after
               treatability/pilot testing.
            4. Confirm removal performance and arrange safe residual disposal.
            """
        ))

    cobalt = values.get("Cobalt")
    if cobalt is not None:
        advice.append((
            "Cobalt Result — Informational",
            f"""
            Reported cobalt concentration: {cobalt} µg/L.

            This application records cobalt for surveillance but does not
            assign a WHO drinking-water guideline value or pass/fail status.
            Interpret the result against the applicable national/local
            requirement and the laboratory method's reporting limit.
            """
        ))

    if not advice:

        advice.append((
            "Routine Water Quality Management",
            """
            No parameter-specific treatment failure
            was identified among the entered results.

            Maintain:

            1. Source protection.
            2. Routine laboratory monitoring.
            3. Safe water storage.
            4. Appropriate disinfection.
            """
        ))

    return advice


# =========================================================
# 5. SAMPLE INFORMATION
# =========================================================

with st.sidebar:

    st.header("Sample Information")

    sample_id = st.text_input(
        "Sample ID",
        "WQ-001"
    )

    source = st.selectbox(
        "Water Source",
        [
            "Tube Well / Bore",
            "Hand Pump",
            "Municipal Supply",
            "Surface Water",
            "Spring",
            "Other"
        ]
    )

    location = st.text_input(
        "District / Tehsil / Location"
    )

    sample_date = st.date_input(
        "Sampling Date",
        value=date.today()
    )

    analyst = st.text_input(
        "Analyst / Laboratory"
    )

    st.divider()

    st.info(
        "Enter only parameters tested by the laboratory. "
        "Leave untested fields blank."
    )


# =========================================================
# 6. LABORATORY INPUT FORM
# =========================================================

with st.form("water_quality_form"):

    values = {}

    # -----------------------------------------------------
    # SECTION A: PHYSICAL PARAMETERS
    # -----------------------------------------------------

    st.header("A. Physical Parameters")

    c1, c2, c3 = st.columns(3)

    for name, col in [
        ("pH", c1),
        ("Turbidity", c2),
        ("Colour", c3)
    ]:

        values[name] = col.number_input(
            f"{name} ({LIMITS[name]['unit']})",
            min_value=0.0,
            max_value=14.0 if name == "pH" else None,
            value=None,
            step=0.1,
            key=f"input_{name}"
        )

    st.divider()

    # -----------------------------------------------------
    # SECTION B: GENERAL WATER QUALITY
    # -----------------------------------------------------

    st.header("B. General Water Quality Parameters")

    c1, c2, c3 = st.columns(3)

    for name, col in [
        ("TDS", c1),
        ("Electrical Conductivity", c2),
        ("Total Hardness", c3)
    ]:

        unit = (
            LIMITS[name]["unit"]
            if name in LIMITS
            else INFORMATIONAL_PARAMETERS[name]
        )

        values[name] = col.number_input(
            f"{name} ({unit})",
            min_value=0.0,
            value=None,
            step=0.1,
            key=f"input_{name}"
        )

    st.divider()

    # -----------------------------------------------------
    # SECTION C: MAJOR CATIONS
    # -----------------------------------------------------

    st.header("C. Major Cations / Mineral Parameters")

    st.caption(
        "These parameters help interpret mineral composition "
        "and water hardness."
    )

    c1, c2, c3, c4 = st.columns(4)

    for name, col in [
        ("Calcium", c1),
        ("Magnesium", c2),
        ("Sodium", c3),
        ("Potassium", c4)
    ]:

        values[name] = col.number_input(
            f"{name} (mg/L)",
            min_value=0.0,
            value=None,
            step=0.1,
            key=f"input_{name}"
        )

    st.divider()

    # -----------------------------------------------------
    # SECTION D: MAJOR ANIONS
    # -----------------------------------------------------

    st.header("D. Major Anions")

    c1, c2, c3 = st.columns(3)

    for name, col in [
        ("Chloride", c1),
        ("Sulphate", c2)
    ]:

        values[name] = col.number_input(
            f"{name} (mg/L)",
            min_value=0.0,
            value=None,
            step=0.1,
            key=f"input_{name}"
        )

    # -----------------------------------------------------
    # SECTION E: HEALTH-RELATED PARAMETERS
    # -----------------------------------------------------

    st.divider()

    st.header("E. Health-Related Chemical Parameters")

    c1, c2, c3 = st.columns(3)

    for name, col in [
        ("Arsenic", c1),
        ("Fluoride", c2),
        ("Nitrate", c3),
        ("Nitrite", c1),
        ("Iron", c2),
        ("Manganese", c3)
    ]:

        values[name] = col.number_input(
            f"{name} ({LIMITS[name]['unit']})",
            min_value=0.0,
            value=None,
            step=0.1 if name == "Arsenic" else 0.01,
            key=f"input_{name}"
        )

    st.divider()

    # -----------------------------------------------------
    # SECTION F: TRACE METALS
    # -----------------------------------------------------

    st.header("F. Trace Metals / Heavy Metals")

    st.caption(
        "Enter laboratory results in µg/L. Cobalt is recorded as "
        "informational only because this application does not assign it "
        "a WHO drinking-water guideline value."
    )

    trace_cols = st.columns(5)
    for name, col in zip(
        ["Lead", "Cadmium", "Nickel", "Antimony", "Cobalt"],
        trace_cols
    ):
        values[name] = col.number_input(
            f"{name} ({LIMITS[name]['unit'] if name in LIMITS else INFORMATIONAL_PARAMETERS[name]})",
            min_value=0.0,
            value=None,
            step=0.1,
            key=f"input_{name}"
        )

    st.divider()

    # -----------------------------------------------------
    # SECTION G: DISINFECTION
    # -----------------------------------------------------

    st.header("F. Disinfection Parameters")

    values["Residual Chlorine"] = st.number_input(
        "Residual Free Chlorine (mg/L)",
        min_value=0.0,
        value=None,
        step=0.01
    )

    st.divider()

    # -----------------------------------------------------
    # SECTION H: MICROBIOLOGICAL PARAMETERS
    # -----------------------------------------------------

    st.header("H. Microbiological Parameters")

    c1, c2 = st.columns(2)

    ecoli = c1.selectbox(
        "E. coli / Thermotolerant Coliform",
        [
            "Not Tested",
            "Not Detected",
            "Detected"
        ]
    )

    total_coliform = c2.selectbox(
        "Total Coliform",
        [
            "Not Tested",
            "Not Detected",
            "Detected"
        ]
    )

    submitted = st.form_submit_button(
        "ASSESS WATER SAMPLE",
        type="primary",
        use_container_width=True
    )


# =========================================================
# 7. WATER QUALITY ASSESSMENT
# =========================================================

if submitted:

    measured = {
        k: v for k, v in values.items()
        if v is not None
    }

    microbes = {
        "E. coli": ecoli,
        "Total Coliform": total_coliform
    }

    failed = [
        name for name, value in measured.items()
        if name in LIMITS
        and parameter_status(name, value) == "Fail"
    ]

    micro_positive = (
        ecoli == "Detected"
        or total_coliform == "Detected"
    )

    micro_complete = (
        ecoli == "Not Detected"
        and total_coliform == "Not Detected"
    )

    required_core = [
        "pH",
        "Turbidity",
        "TDS",
        "Arsenic",
        "Fluoride",
        "Nitrate"
    ]

    missing_core = [
        name for name in required_core
        if name not in measured
    ]

    arsenic = measured.get("Arsenic")
    arsenic_health_concern = (
        arsenic is not None and arsenic > 10
    )

    st.divider()

    st.header("Water Quality Assessment Results")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Parameters Entered",
        len(measured)
    )

    c2.metric(
        "Failed Parameters",
        len(failed)
    )

    c3.metric(
        "Microbiological Status",
        "Positive" if micro_positive
        else "Clear" if micro_complete
        else "Pending"
    )

    if failed or micro_positive:

        st.error("🚫 UNFIT FOR DRINKING")

        st.write(
            "One or more tested parameters have failed "
            "the configured screening criteria."
        )

    elif (
        micro_complete
        and not missing_core
        and not arsenic_health_concern
    ):

        st.success(
            "✅ FIT ON THE PARAMETERS TESTED"
        )

        st.warning(
            "This is not a complete regulatory certification. "
            "Untested contaminants and distribution-system "
            "safety must also be considered."
        )

    else:

        st.warning(
            "⚠️ FITNESS NOT CONFIRMED"
        )

        if arsenic_health_concern:
            st.write(
                "The arsenic result exceeds the WHO guideline of "
                "10 µg/L. Fitness is not confirmed, even if it is "
                "below the configured screening limit."
            )
        else:
            st.write(
                "Important chemical or microbiological "
                "parameters have not been tested."
            )


    # =====================================================
    # 8. PARAMETER-WISE RESULTS
    # =====================================================

    st.header("Parameter-wise Laboratory Results")

    rows = []

    for name, value in values.items():

        if name in LIMITS:

            status = parameter_status(name, value)

            limit = LIMITS[name]["limit"]

            unit = LIMITS[name]["unit"]

        else:

            status = parameter_status(name, value)

            limit = "Informational Only"

            unit = INFORMATIONAL_PARAMETERS[name]

        rows.append({

            "Parameter": name,

            "Result": (
                value if value is not None
                else "Not Tested"
            ),

            "Unit": unit,

            "Screening Limit": limit,

            "Status": status

        })

    for name, result in microbes.items():

        rows.append({

            "Parameter": name,

            "Result": result,

            "Unit": "per 100 mL",

            "Screening Limit": "Not Detected",

            "Status": (
                "Fail" if result == "Detected"
                else "Pass" if result == "Not Detected"
                else "Not Tested"
            )

        })

    results_df = pd.DataFrame(rows)

    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True
    )


    # =====================================================
    # 9. TREATMENT RECOMMENDATIONS
    # =====================================================

    st.header("Recommended Water Treatment Technologies")

    st.caption(
        "Preliminary recommendations based on failed parameters. "
        "Final selection requires engineering and treatability assessment."
    )

    recommendations = treatment_advice(
        measured,
        microbes
    )

    for title, detail in recommendations:

        with st.expander(title, expanded=True):

            st.write(detail)


    # =====================================================
    # 10. ARSENIC HEALTH ALERT
    # =====================================================

    if arsenic_health_concern:

        st.warning(
            """
            ARSENIC HEALTH ALERT

            Result exceeds the WHO guideline of 10 µg/L.

            The configured screening comparison
            in this application is 50 µg/L.

            Confirm the currently applicable standard
            and consider arsenic-specific treatment.
            """
        )


    # =====================================================
    # 11. ADDITIONAL RECOMMENDATIONS
    # =====================================================

    st.header("Additional Technical Recommendations")

    recommendations = [

        "Repeat failed parameters using properly collected and preserved samples.",

        "Conduct complete chemical and microbiological analysis.",

        "Perform seasonal groundwater quality assessment.",

        "Compare calcium and magnesium with total hardness.",

        "Perform jar testing where coagulation is required.",

        "Determine plant capacity according to population and water demand.",

        "Calculate chemical consumption and operational costs.",

        "Provide safe sludge and RO reject-water disposal arrangements.",

        "Establish routine monitoring and preventive maintenance.",

        "Verify treated-water quality at plant outlet and consumer endpoints."

    ]

    for item in recommendations:

        st.markdown(f"- {item}")


    # =====================================================
    # 12. DOWNLOAD RESULTS
    # =====================================================

    st.header("Download Laboratory Assessment")

    report_lines = [
        " Water Quality Assessment & Treatment Advisor",
        "Laboratory Assessment Report",
        "",
        f"Sample ID: {sample_id}",
        f"Water Source: {source}",
        f"Location: {location}",
        f"Sampling Date: {sample_date}",
        f"Analyst: {analyst}",
        "",
        "Parameter-wise Laboratory Results",
        "Parameter | Result | Unit | Screening Limit | Status",
        "-" * 88,
    ]
    for _, row in results_df.iterrows():
        report_lines.append(
            f"{row['Parameter']} | {row['Result']} | {row['Unit']} | "
            f"{row['Screening Limit']} | {row['Status']}"
        )
    report_lines.extend([
        "",
        "Screening results are preliminary and are not regulatory certification.",
        "Confirm applicable standards and consult an accredited laboratory.",
    ])
    pdf_data = create_pdf_report(report_lines)

    st.download_button(

        label="Download Water Quality Report (PDF)",

        data=pdf_data,

        file_name=f"{sample_id}_water_quality_report.pdf",

        mime="application/pdf"

    )

    st.divider()

    st.write(f"**Sample ID:** {sample_id}")

    st.write(f"**Water Source:** {source}")

    st.write(f"**Location:** {location}")

    st.write(f"**Sampling Date:** {sample_date}")

    st.write(f"**Analyst:** {analyst}")


# =========================================================
# 13. REFERENCE LIMITS
# =========================================================

with st.expander("View Configured Water Quality Screening Limits"):

    limit_rows = []

    for name, details in LIMITS.items():

        limit_rows.append({

            "Parameter": name,

            "Unit": details["unit"],

            "Screening Limit": details["limit"]

        })

    st.dataframe(

        pd.DataFrame(limit_rows),

        use_container_width=True,

        hide_index=True

    )

    st.subheader("Mineral Parameter Screening Limits")

    mineral_rows = []

    for name in [
        "Calcium",
        "Magnesium",
        "Sodium",
        "Potassium"
    ]:

        mineral_rows.append({

            "Parameter": name,

            "Unit": "mg/L",

            "Maximum Limit": LIMITS[name]["limit"],

            "Classification": "Pass/Fail applied"

        })

    st.dataframe(

        pd.DataFrame(mineral_rows),

        use_container_width=True,

        hide_index=True

    )

    st.markdown("""
    **Technical notes:**

    - Screening limits are illustrative; confirm the currently applicable local standard before use.
    - WHO arsenic guideline: 10 µg/L.
    - WHO trace-metal guideline values used here: lead 10 µg/L (provisional),
      cadmium 3 µg/L, nickel 70 µg/L and antimony 20 µg/L.
    - Cobalt is informational only; no WHO guideline value is configured.
    - The configured arsenic comparison is 50 µg/L (confirm current local requirements).
        - Calcium, magnesium, sodium and potassium are screened
            against the maximum limits shown above; conductivity is informational.
    - Nitrate is entered as NO₃, not NO₃-N.
    - Lead, cadmium, nickel and antimony are entered in µg/L and compared
      with WHO drinking-water guideline values (lead 10, cadmium 3,
      nickel 70 and antimony 20 µg/L); verify applicable Pakistan standards.
    - Cobalt is entered in µg/L for information only; no pass/fail limit is
      configured in this application.
    - Treatment recommendations are preliminary.
    - This application is not a substitute for accredited
      laboratory interpretation or regulatory approval.
    """)


# =========================================================
# WATER-BORNE DISEASE INFORMATION
# =========================================================

with st.expander("Water-Borne Diseases: Symptoms and Prevention"):

    st.warning(
        "General health information only; this section cannot diagnose disease. "
        "Water test results do not identify a specific pathogen."
    )

    st.dataframe(
        pd.DataFrame([
            {
                "Disease": "Cholera",
                "Cause": "Vibrio cholerae bacteria",
                "Common symptoms": "Watery diarrhoea, vomiting, rapid dehydration",
            },
            {
                "Disease": "Typhoid fever",
                "Cause": "Salmonella Typhi bacteria",
                "Common symptoms": "Prolonged fever, headache, weakness, abdominal symptoms",
            },
            {
                "Disease": "Dysentery",
                "Cause": "Shigella bacteria or other pathogens",
                "Common symptoms": "Diarrhoea (sometimes bloody), fever, abdominal cramps",
            },
            {
                "Disease": "Hepatitis A and E",
                "Cause": "Hepatitis A or E viruses",
                "Common symptoms": "Fatigue, nausea, abdominal discomfort, jaundice",
            },
            {
                "Disease": "Giardiasis",
                "Cause": "Giardia parasite",
                "Common symptoms": "Diarrhoea, gas, cramps, nausea",
            },
        ]),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown(
        "**Prevention:** drink water confirmed safe, follow local boil-water "
        "and public-health advisories, protect water sources, clean and cover "
        "storage containers, and wash hands with soap. A detected *E. coli* "
        "result suggests possible faecal contamination but does not identify a "
        "disease; a non-detect result does not rule out every pathogen. Seek "
        "medical care for severe dehydration, bloody diarrhoea, jaundice, or "
        "persistent fever."
    )


with st.expander("Health Effects of Excess Chemicals and Low-Mineral Water"):

    st.warning(
        "These are chemical-exposure effects, not infectious water-borne diseases. "
        "Risk depends on concentration, duration, and individual health; a water "
        "test alone cannot diagnose illness."
    )

    st.dataframe(
        pd.DataFrame([
            {
                "Substance": "Arsenic",
                "Potential health effects of prolonged excess exposure":
                    "Skin changes and lesions; increased risk of skin, bladder, and lung cancers; cardiovascular and developmental effects.",
            },
            {
                "Substance": "Lead",
                "Potential health effects of prolonged excess exposure":
                    "Can harm brain and nervous-system development in children, lower IQ, and cause kidney and cardiovascular effects in adults. No safe level of lead exposure in children is known.",
            },
            {
                "Substance": "Mercury",
                "Potential health effects of prolonged excess exposure":
                    "Effects depend on the mercury form and exposure. Excess exposure can harm the nervous system and kidneys; fetal and childhood brain development is especially vulnerable.",
            },
            {
                "Substance": "Selenium",
                "Potential health effects of prolonged excess exposure":
                    "Excess intake (selenosis) can cause hair and nail brittleness or loss, skin changes, gastrointestinal symptoms, and neurological effects.",
            },
            {
                "Substance": "Nickel",
                "Potential health effects of high exposure":
                    "May cause gastrointestinal effects; people sensitized to nickel can experience allergic reactions. Prolonged or high exposure may affect the kidneys.",
            },
            {
                "Substance": "Cadmium",
                "Potential health effects of prolonged excess exposure":
                    "Can damage the kidneys and, with long-term exposure, weaken bones; cadmium is also classified as a human carcinogen by inhalation exposure.",
            },
            {
                "Substance": "Antimony",
                "Potential health effects of prolonged excess exposure":
                    "Effects depend on the chemical form and exposure; excessive exposure may cause gastrointestinal effects and other systemic toxicity.",
            },
            {
                "Substance": "Cobalt",
                "Potential health effects of excess exposure":
                    "Excessive exposure can affect the thyroid, heart and blood system; interpret water results using applicable national guidance and exposure context.",
            },
            {
                "Substance": "Iron",
                "Potential health effects of prolonged excess exposure":
                    "Often causes taste, colour, and staining problems; high intake may cause gastrointestinal effects. Iron overload is a concern especially for susceptible people, not a typical water-borne infection.",
            },
            {
                "Substance": "Fluoride",
                "Potential health effects of prolonged excess exposure":
                    "Dental fluorosis during tooth development; substantially prolonged high exposure can cause skeletal fluorosis and bone/joint problems.",
            },
            {
                "Substance": "Nitrate",
                "Potential health effects of high exposure":
                    "Can cause methemoglobinemia (reduced oxygen delivery), particularly in infants; use safe alternative water for infant formula if advised by health authorities.",
            },
            {
                "Substance": "Nitrite",
                "Potential health effects of high exposure":
                    "Can cause methemoglobinemia and impaired oxygen delivery; infants are especially vulnerable.",
            },
            {
                "Substance": "Very low-mineral water",
                "Potential health effects / considerations":
                    "Evidence of direct harm from low mineral content alone is limited. It may taste flat and can be more corrosive; desalinated/RO water may have reduced calcium and magnesium. A varied diet is the main mineral source; remineralize treated water when appropriate and follow local guidance.",
            },
        ]),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown(
        "**Action:** do not use water exceeding applicable chemical limits for "
        "drinking or cooking until a competent authority or accredited laboratory "
        "confirms a safe alternative or effective treatment."
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    " Water Quality Assessment & Treatment Advisor | "
    "Laboratory Decision Support Prototype"
)
