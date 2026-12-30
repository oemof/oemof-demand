==================
BDEW Load Profiles
==================

Using the oemof-demand you can create heat and electrical profiles by scaling the BDEW profiles to your desired annual demand.
The BDEW profiles are the standard load profiles from BDEW.

Heat Profiles
~~~~~~~~~~~~~

Description
+++++++++++

Heat profiles are created according to the approach described in the corresponding BDEW guideline.

The method was originally established in this `PhD Thesis at TU Munich <https://nbn-resolving.org/urn:nbn:de:bvb:91-diss2003100715846>`_.

The approach for generating heat demand profiles is described in section 4.1 (Synthetic load profile approach).

.. math::

    Q_{day}(\theta) = KW \cdot h(\theta) \cdot F \cdot SF

| **KW**: Kundenwert (customer value). Daily consumption of customer at :math:`\approx 8 ^\circ C`, depending on SLP type and Temperature timeseries.
| **h**: h-Wert (h-value) , depending on SLP type and daily mean temperature.
| **F**: Wochentagsfaktor (week day factor), depending on SLP type and day of the week.
| **T**: Daily mean temperature 2 meters above the ground (simple mean or "geometric series", which means a weighted sum over the previous days).
| **SF**: Stundenfaktor (hour factor)

The geometric series approach is meant to account for thermal inertia.

.. math::

   \theta = \frac{T_t + 0.5 \cdot T_{t-1} + 0.25 \cdot T_{t-2} + 0.125 \cdot T_{t-3}}{1 + 0.5 + 0.25 + 0.125}

Depending on the profile type, different coefficients A, B, C, D for the sigmoid function are used.

.. math::

   h(\theta) &= \frac{A}{1+(\frac{B}{\theta-\theta_0})^C} + D \\

   \theta_0 &= 40^\circ C

Types of houses:

| **EFH**: Einfamilienhaus (single family house)
| **MFH**: Mehrfamilienhaus (multi family house)
| **GMK**: Metall und Kfz (metal and automotive)
| **GHA**: Einzel- und Großhandel (retail and wholesale)
| **GKO**: Gebietskörperschaften, Kreditinstitute und Versicherungen (Local authorities, credit institutions and insurance companies)
| **GBD**: sonstige betriebliche Dienstleistung (other operational services)
| **GGA**: Gaststätten (restaurants)
| **GBH**: Beherbergung (accommodation)
| **GWA**: Wäschereien, chemische Reinigungen (laundries, dry cleaning)
| **GGB**: Gartenbau (horticulture)
| **GBA**: Backstube (bakery)
| **GPD**: Papier und Druck (paper and printing)
| **GMF**: haushaltsähnliche Gewerbebetriebe (household-like business enterprises)
| **GHD**: Summenlastprofil Gewerbe/Handel/Dienstleistungen (Total load profile Business/Commerce/Services)

Building class:

The parameter ``building_class`` (German: *Baualtersklasse*) selects the
temperature-response parameters stored in ``shlp_sigmoid_factors.csv`` and
``shlp_hour_factors.csv``:

* **Non-residential profiles** (all ``shlp_type`` values except ``EFH`` and
  ``MFH``): ``building_class`` must be ``0`` (the default).
* **Residential profiles** (``EFH`` and ``MFH``): ``building_class`` must be
  an integer from ``1`` to ``11``:

  * **Classes 1 to 10** represent ten graduated residential building classes
    ordered from ``1`` (steepest winter-to-summer ratio, corresponding to
    older, less-insulated buildings) to ``10`` (flattest seasonal profile with
    a higher relative summer/warm-water share, corresponding to newer,
    better-insulated buildings). The bundled parameters vary smoothly across
    classes ``1`` to ``10`` and do not map to an official table of
    construction-year ranges (such as TABULA age bands).
  * **Class 11** represents the average German residential building stock
    (matching the nationwide BDEW average sigmoid profiles ``DE_HEF04`` for
    ``EFH`` and ``DE_HMF04`` for ``MFH``) and can be used when the specific
    building class is unknown. Numerically, its stored parameters equal the
    arithmetic mean of classes ``3`` and ``4``; it is **not** a newer or
    better-insulated class beyond class ``10``.

Usage
+++++

.. code-block:: python

    from oemof.demand import bdew

    ...

Electrical Profiles
~~~~~~~~~~~~~~~~~~~

Description
+++++++++++

The electrical profiles are the standard load profiles from BDEW. All profiles
have a resolution of 15 minutes. They are based on measurements in the German
electricity sector. There is a dynamic function (h0_dyn) for the houshold (h0)
profile that better takes the seasonal variance into account [`BDEW <https://www.bdew.de/energie/standardlastprofile-strom/>`_].

.. math::

    F_t = -3,92\cdot10^{-10} \cdot t^4 + 3,2\cdot10^{-7} \cdot t^3– 7,02\cdot10^{-5}\cdot t^2 + 2,1\cdot10^{-3}\cdot t + 1,24

With `t` the day of the year as a decimal number.

The following profile types are available.
Be aware that the types in Python code are strings in **lowercase**.

.. csv-table:: German (original) [`Wikipedia <https://de.wikipedia.org/wiki/Standardlastprofil>`_]
   :header: Typ,Beschreibung,Erläuterung
   :widths: 10, 40, 50

    G0, "Gewerbe allgemein", "Gewogener Mittelwert der Profile G1-G6"
    G1, "Gewerbe werktags 8–18 Uhr", "z.B. Büros, Arztpraxen, Werkstätten, Verwaltungseinrichtungen"
    G2, "Gewerbe mit starkem bis überwiegendem Verbrauch in den Abendstunden","z.B. Sportvereine, Fitnessstudios, Abendgaststätten"
    G3, "Gewerbe durchlaufend", "z.B. Kühlhäuser, Pumpen, Kläranlagen"
    G4, "Laden/Friseur",
    G5, "Bäckerei mit Backstube",
    G6, "Wochenendbetrieb", "z.B. Kinos"
    G7, "Mobilfunksendestation", "durchgängiges Bandlastprofil"
    L0, "Landwirtschaftsbetriebe allgemein", "Gewogener Mittelwert der Profile L1 und L2"
    L1, "Landwirtschaftsbetriebe mit Milchwirtschaft/Nebenerwerbs-Tierzucht",
    L2, "Übrige Landwirtschaftsbetriebe",
    H0/H0_dyn, "Haushalt/Haushalt dynamisiert",


.. csv-table:: British English (translation)
   :header: type, description, explanation
   :widths: 10, 40, 50

    G0, "General trade/business/commerce", "Weighted average of profiles G1-G6"
    G1, "Business on weekdays 8 a.m. - 6 p.m.", "e.g. offices, doctors' surgeries, workshops, administrative facilities"
    G2, "Businesses with heavy to predominant consumption in the evening hours", "e.g. sports clubs, fitness studios, evening restaurants"
    G3, "Continuous business", "e.g. cold stores, pumps, sewage treatment plants"
    G4, "Shop/barber shop"
    G5, "Bakery with bakery"
    G6, "Weekend operation", "e.g. cinemas"
    G7, "Mobile phone transmitter station", "continuous band load profile"
    L0, "General farms", "Weighted average of profiles L1 and L2"
    L1, "Farms with dairy farming/part-time livestock farming",
    L2, "Other farms",
    H0/H0_dyn, "Household/dynamic houshold",


Further information in German language is available at the
`BDEW <https://www.bdew.de/energie/standardlastprofile-strom/>`_.

Usage
+++++

.. code-block:: python

    from oemof.demand import bdew
    e_slp = bdew.ElecSlp(year=2020)

    # get all available types
    print(e_slp.get_profiles().columns)

    # get the "h0" and "g0" profile
    profiles = e_slp.get_profiles("h0", "g0")

    # get scaled profiles
    scaled_profiles = e_slp.get_scaled_profiles({"h0": 3000, "g0": 5000})

    # get scaled profiles with power values instead of energy values
    # a conversion_factor of 4 will convert Wh, kWh etc. to W, kW
    e_slp.get_scaled_power_profiles({"h0": 3000, "g0": 5000}, conversion_factor=4)

    # add holidays, holidays are treated as Sundays; without the holidays
    # argument a warning is issued and public holidays are treated as the
    # weekday they fall on (pass holidays=[] to silence the warning)
    holidays = {
        datetime.date(2010, 1, 1): "New year",
        datetime.date(2010, 10, 3): "Day of German Unity",
    }
    e_slp = bdew.ElecSlp(year=2010, holidays=holidays)

    # holiday dictionaries can be created using workalendar
    # https://github.com/workalendar/workalendar
