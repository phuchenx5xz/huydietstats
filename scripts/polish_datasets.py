"""Polish and sanitize all 5 chapter JSON datasets:
- Remove stray Doane Excel datafile labels & broken 1-row tables
- Rebuild clean aligned HTML tables for all contingency & sample-data exercises
- Fix currency spans inside $...$ and HTML-escape < / > inside inline math
- Convert raw Doane Unicode/subscript/superscript math expressions in questionHtml to KaTeX
- Unify sectionTopic labels (removing '(Slide LX)' separation)
"""

from __future__ import annotations

import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXACT_QHTML_OVERRIDES: dict[str, str] = {
    "ch05-doane-5.57": (
        "<p>(a) Make your own empirical estimate of the probability that a car is parked “nose first” "
        "(as opposed to “backed in”). Choose a local parking lot, such as a grocery store. Let $A$ be the event "
        "that a car is parked nose first. Out of $n$ cars examined, let $f$ be the number of cars parked nose first. "
        "Then $P(A) = f/n$. (b) Do you feel your sample is large enough to have a reliable empirical probability? "
        "(c) If you had chosen a different parking lot (such as a church or a police station), would you expect "
        "the estimate of $P(A)$ to be similar? That is, would $P(A \\mid \\text{church}) = P(A \\mid \\text{police station})$? Explain.</p>"
    ),
    "ch05-doane-5.58": (
        "<p>(a) Make your own empirical estimate of the probability that a page in this book contains a figure. "
        "For $n$ pages sampled (chosen using random numbers or some other random method), let $f$ be the number "
        "of pages with a figure. Then $P(A) = f/n$. (b) Do you feel your sample is large enough to have a reliable "
        "empirical probability? (c) If you had chosen a different textbook (such as a biology book or an art history book), "
        "would you expect $P(A)$ to be similar? That is, would $P(A \\mid \\text{biology}) = P(A \\mid \\text{art history})$? Explain.</p>"
    ),
    "ch05-doane-5.93": (
        "<p>Four students divided the task of surveying the types of vehicles in parking lots of four different shopping malls. "
        "Each student examined 100 cars in each of four large suburban malls, resulting in the $5 \\times 4$ contingency table shown below. "
        "(a) Calculate each probability (i–vi) and explain in words what it means. "
        "(b) Do you see evidence that vehicle type is not independent of mall location? Explain. "
        "(Data are from an independent project by MBA students Steve Bennett, Alicia Morais, Steve Olson, and Greg Corda.)</p>"
        "<p>(i) $P(C)$ &emsp; (ii) $P(G)$ &emsp; (iii) $P(V \\mid S)$ &emsp; (iv) $P(C \\mid J)$ &emsp; (v) $P(C \\text{ and } G)$ &emsp; (vi) $P(T \\text{ and } O)$</p>"
        "<table>"
        "<tr><th>Vehicle Type</th><th>Somerset (S)</th><th>Oakland (O)</th><th>Great Lakes (G)</th><th>Jamestown (J)</th><th>Row Total</th></tr>"
        "<tr><td>Car (C)</td><td>44</td><td>49</td><td>36</td><td>64</td><td>193</td></tr>"
        "<tr><td>Minivan (M)</td><td>21</td><td>15</td><td>18</td><td>13</td><td>67</td></tr>"
        "<tr><td>Full-size van (F)</td><td>2</td><td>3</td><td>3</td><td>2</td><td>10</td></tr>"
        "<tr><td>SUV (V)</td><td>19</td><td>27</td><td>26</td><td>12</td><td>84</td></tr>"
        "<tr><td>Truck (T)</td><td>14</td><td>6</td><td>17</td><td>9</td><td>46</td></tr>"
        "<tr><td><strong>Column Total</strong></td><td><strong>100</strong></td><td><strong>100</strong></td><td><strong>100</strong></td><td><strong>100</strong></td><td><strong>400</strong></td></tr>"
        "</table>"
    ),
    "ch05-doane-5.94": (
        "<p>Refer to the contingency table shown below (Smoking by Race for Males Aged 18–24). "
        "(a) Calculate each probability (i–vi) and explain in words what it means. "
        "(b) Do you see evidence that smoking and race are not independent? Explain. "
        "(c) Do the smoking rates shown here correspond to your experience? "
        "(d) Why might public health officials be interested in this type of data?</p>"
        "<p>(i) $P(S)$ &emsp; (ii) $P(W)$ &emsp; (iii) $P(S \\mid W)$ &emsp; (iv) $P(S \\mid B)$ &emsp; (v) $P(S \\text{ and } W)$ &emsp; (vi) $P(N \\text{ and } B)$</p>"
        "<table>"
        "<tr><th>Race</th><th>Smoker (S)</th><th>Nonsmoker (N)</th><th>Row Total</th></tr>"
        "<tr><td>White (W)</td><td>290</td><td>560</td><td>850</td></tr>"
        "<tr><td>Black (B)</td><td>30</td><td>120</td><td>150</td></tr>"
        "<tr><td><strong>Column Total</strong></td><td><strong>320</strong></td><td><strong>680</strong></td><td><strong>1,000</strong></td></tr>"
        "</table>"
    ),
    "ch05-doane-5.95": (
        "<p>Analysis of forecasters’ interest rate predictions over the period 1982–1990 was intended to see whether "
        "the predictions corresponded to what actually happened. The $2 \\times 2$ contingency table below shows the "
        "frequencies of actual and predicted interest rate movements. (a) Calculate each probability (i–vi) and explain "
        "in words what it means. (b*) Do you think that the forecasters’ predictions were accurate? Explain. "
        "(Data are from R. A. Kolb and H. O. Steckler, “How Well Do Analysts Forecast Interest Rates?” <em>Journal of Forecasting</em> 15 [1996], pp. 385–394.)</p>"
        "<p>(i) $P(F^-)$ &emsp; (ii) $P(A^+)$ &emsp; (iii) $P(A^- \\mid F^-)$ &emsp; (iv) $P(A^+ \\mid F^+)$ &emsp; (v) $P(A^+ \\text{ and } F^+)$ &emsp; (vi) $P(A^- \\text{ and } F^-)$</p>"
        "<table>"
        "<tr><th>Forecast Change</th><th>Actual Decline ($A^-$)</th><th>Actual Rise ($A^+$)</th><th>Row Total</th></tr>"
        "<tr><td>Decline ($F^-$)</td><td>7</td><td>12</td><td>19</td></tr>"
        "<tr><td>Rise ($F^+$)</td><td>9</td><td>6</td><td>15</td></tr>"
        "<tr><td><strong>Column Total</strong></td><td><strong>16</strong></td><td><strong>18</strong></td><td><strong>34</strong></td></tr>"
        "</table>"
    ),
    "ch05-doane-5.96": (
        "<p>High levels of cockpit noise in an aircraft can damage the hearing of pilots who are exposed to this hazard "
        "for many hours. Cockpit noise in a jet aircraft is mostly due to airflow at hundreds of miles per hour. "
        "This $3 \\times 3$ contingency table shows 61 observations of data collected by an airline pilot using a handheld "
        "sound meter in a certain aircraft cockpit. Noise level is defined as “low” (under 88 decibels), “medium” "
        "(88 to 91 decibels), or “high” (92 decibels or more). There are three flight phases (climb, cruise, descent). "
        "(a) Calculate each probability (i–vi) and explain in words what it means. "
        "(b) Do you see evidence that noise level depends on flight phase? Explain. "
        "(c) Where else might ambient noise be an ergonomic issue?</p>"
        "<p>(i) $P(B)$ &emsp; (ii) $P(L)$ &emsp; (iii) $P(H \\mid C)$ &emsp; (iv) $P(H \\mid D)$ &emsp; (v) $P(L \\text{ and } B)$ &emsp; (vi) $P(L \\text{ and } C)$</p>"
        "<table>"
        "<tr><th>Noise Level</th><th>Climb (B)</th><th>Cruise (C)</th><th>Descent (D)</th><th>Row Total</th></tr>"
        "<tr><td>Low (L)</td><td>6</td><td>2</td><td>6</td><td>14</td></tr>"
        "<tr><td>Medium (M)</td><td>18</td><td>3</td><td>8</td><td>29</td></tr>"
        "<tr><td>High (H)</td><td>1</td><td>3</td><td>14</td><td>18</td></tr>"
        "<tr><td><strong>Column Total</strong></td><td><strong>25</strong></td><td><strong>8</strong></td><td><strong>28</strong></td><td><strong>61</strong></td></tr>"
        "</table>"
    ),
    "ch06-doane-6.107": (
        "<p>A manufacturer fills one-gallon cans (3,785 ml) on an assembly line in two independent steps. "
        "First, a high-volume spigot injects most of the paint rapidly. Next, a more precise but slower spigot tops off the can. "
        "The fill amount in each step is a normally distributed random variable. For step one, $\\mu_1 = 3,420$ ml and $\\sigma_1 = 10$ ml, "
        "while for step two $\\mu_2 = 390$ ml and $\\sigma_2 = 2$ ml. Find the mean and standard deviation of the total fill $X_1 + X_2$.</p>"
    ),
    "ch07-doane-7.66": (
        "<p>Which of the following could be probability density functions for a continuous random variable? Explain.</p>"
        "<p>(a) $f(x) = 0.50$ for $0 \\le x \\le 2$ &emsp; (b) $f(x) = 2 - x$ for $0 \\le x \\le 2$ &emsp; (c) $f(x) = 0.5x$ for $0 \\le x \\le 2$</p>"
    ),
    "ch07-doane-7.91": (
        "<p>John can take either of two routes (A or B) to LAX airport. At midday on a typical Wednesday the travel time "
        "on either route is normally distributed with parameters $\\mu_A = 54$ minutes, $\\sigma_A = 6$ minutes, "
        "$\\mu_B = 60$ minutes, and $\\sigma_B = 3$ minutes. (a) Which route should he choose if he must be at the airport "
        "in 54 minutes to pick up his spouse? (b) Sixty minutes? (c) Sixty-six minutes? Explain carefully.</p>"
    ),
    "ch08-doane-8.60": (
        '<p>A random sample of 30 lunch orders at Noodles and Company showed a mean bill of <span class="currency">$</span>10.36 '
        'with a standard deviation of <span class="currency">$</span>5.31. Find the 95 percent confidence interval for the mean bill of all lunch orders.</p>'
    ),
    "ch08-doane-8.62": (
        "<p>A random sample of 10 miniature Tootsie Rolls was taken from a bag. Each piece was weighed on a very accurate scale. The results in grams were:</p>"
        "<table><tr><td>3.087</td><td>3.131</td><td>3.241</td><td>3.241</td><td>3.270</td><td>3.353</td><td>3.400</td><td>3.411</td><td>3.437</td><td>3.477</td></tr></table>"
        "<p>(a) Construct a 90 percent confidence interval for the true mean weight. "
        "(b) What sample size would be necessary to estimate the true weight with an error of $\\pm 0.03$ gram with 90 percent confidence? "
        "(Data are from a project by MBA student Henry Scussel.)</p>"
    ),
    "ch08-doane-8.63": (
        "<p>Statistics students were asked to go home and fill a 1-cup measure with raisin bran, tap the cup lightly on the counter "
        "three times to settle the contents, if necessary add more raisin bran to bring the contents exactly up to the 1-cup line, "
        "spread the contents on a large plate, and count the raisins. For the 13 students who chose Kellogg’s brand, the reported results were:</p>"
        "<table><tr><td>23</td><td>33</td><td>44</td><td>36</td><td>29</td><td>42</td><td>31</td><td>33</td><td>61</td><td>36</td><td>34</td><td>23</td><td>24</td></tr></table>"
        "<p>Construct a 90 percent confidence interval for the mean number of raisins per cup. Show your work clearly.</p>"
    ),
    "ch08-doane-8.66": (
        "<p>A sample of 20 pages was taken from a Yellow Pages directory. On each page, the mean area devoted to display ads was measured "
        "(a display ad is a large block of multicolored illustrations, maps, and text). The data (in square millimeters) are shown below:</p>"
        "<table>"
        "<tr><td>0</td><td>260</td><td>356</td><td>403</td><td>536</td><td>0</td><td>268</td><td>369</td><td>428</td><td>536</td></tr>"
        "<tr><td>268</td><td>396</td><td>469</td><td>536</td><td>162</td><td>338</td><td>403</td><td>536</td><td>536</td><td>130</td></tr>"
        "</table>"
        "<p>(a) Construct a 95 percent confidence interval for the true mean. "
        "(b) What sample size would be needed to obtain an error of $\\pm 20$ square millimeters with 95 percent confidence? "
        "(Data are based on a project by MBA student Daniel R. Dalach.)</p>"
    ),
    "ch08-doane-8.67": (
        "<p>Sixteen owners of 2010 Audi A4 sedans kept track of their average fuel economy (MPG) for a month. "
        "The results are shown below. (a) Construct a 95 percent confidence interval for the mean. "
        "(b) What factor(s) limit the conclusions that can be drawn about the true mean? (Data are from www.fueleconomy.gov.)</p>"
        "<table>"
        "<tr><td>20.8</td><td>20.0</td><td>19.4</td><td>19.7</td><td>21.1</td><td>22.6</td><td>18.3</td><td>20.1</td></tr>"
        "<tr><td>20.5</td><td>19.5</td><td>17.4</td><td>22.4</td><td>18.9</td><td>20.2</td><td>19.6</td><td>19.0</td></tr>"
        "</table>"
    ),
    "ch08-doane-8.70": (
        "<p>Dave the jogger runs the same route every day (about 2.2 miles). On 18 consecutive days, he recorded the number of steps using a pedometer. The results were:</p>"
        "<table>"
        "<tr><td>3,450</td><td>3,363</td><td>3,228</td><td>3,360</td><td>3,304</td><td>3,407</td><td>3,324</td><td>3,365</td><td>3,290</td></tr>"
        "<tr><td>3,289</td><td>3,346</td><td>3,252</td><td>3,237</td><td>3,210</td><td>3,140</td><td>3,220</td><td>3,103</td><td>3,129</td></tr>"
        "</table>"
        "<p>(a) Construct a 95 percent confidence interval for the true mean number of steps Dave takes on his run. "
        "(b) What sample size would be needed to obtain an error of $\\pm 20$ steps with 95 percent confidence? "
        "(c) Using Excel, plot a line chart of the data. What do the data suggest about the pattern over time?</p>"
    ),
    "ch08-doane-8.72": (
        "<p>A random sample of 10 exam scores showed a standard deviation of 7.2 points. Find the 95 percent confidence interval "
        "for the population standard deviation. Use Appendix E to obtain the values of $\\chi^2_L$ and $\\chi^2_U$.</p>"
    ),
    "ch08-doane-8.73": (
        '<p>A random sample of 30 lunch orders at Noodles and Company showed a standard deviation of <span class="currency">$</span>5.31. '
        "Find the 90 percent confidence interval for the population standard deviation. Use Excel to obtain "
        "$\\chi^2_L =$ <code>=CHISQ.INV(α/2, d.f.)</code> and $\\chi^2_U =$ <code>=CHISQ.INV.RT(α/2, d.f.)</code>.</p>"
    ),
    "ch08-doane-8.74": (
        "<p>During the Rose Bowl, the length (in seconds) of 12 randomly chosen commercial breaks during timeouts "
        "(following touchdown, turnover, field goal, or punt) were:</p>"
        "<table><tr><td>65</td><td>75</td><td>85</td><td>95</td><td>80</td><td>100</td><td>90</td><td>80</td><td>85</td><td>85</td><td>60</td><td>65</td></tr></table>"
        "<p>Assuming a normal population, construct a 90 percent confidence interval for the mean length of a commercial break during the Rose Bowl.</p>"
    ),
    "ch08-doane-8.76": (
        "<p>The Environmental Protection Agency (EPA) requires that cities monitor over 80 contaminants in their drinking water. "
        "Samples from the Lake Huron Water Treatment Plant gave the results shown here. Only the range is reported, not the mean. "
        "For each substance, estimate the standard deviation $\\sigma$ by using one of the methods shown in Table 8.11 in Section 8.8.</p>"
        "<table>"
        "<tr><th>Substance</th><th>MCLG Range Detected</th><th>Allowable MCLG</th><th>Origin of Substance</th></tr>"
        "<tr><td>Chromium</td><td>0.47 to 0.69</td><td>100</td><td>Discharge from steel and pulp mills, natural erosion</td></tr>"
        "<tr><td>Barium</td><td>0.004 to 0.019</td><td>2</td><td>Discharge from drilling wastes, metal refineries, natural erosion</td></tr>"
        "<tr><td>Fluoride</td><td>1.07 to 1.17</td><td>4.0</td><td>Natural erosion, water additive, discharge from fertilizer and aluminum factories</td></tr>"
        "</table>"
        "<p><small>MCLG = Maximum contaminant level goal.</small></p>"
    ),
    "ch09-doane-9.81": (
        "<p>On eight Friday quizzes, Bob received scores of 80, 85, 95, 92, 89, 84, 90, 92. He tells Prof. Hardtack that he is really "
        "a 90+ performer, but this sample just happened to fall below his true performance level. "
        "(a) State an appropriate pair of hypotheses. "
        "(b) State the formula for the test statistic and show your decision rule using the 1 percent level of significance. "
        "(c) Carry out the test. Show your work. "
        "(d) What assumptions are required? "
        "(e) Use Excel to find the $p$-value and interpret it.</p>"
    ),
    "ch09-doane-9.88": (
        "<p>Ages for the 2009 Boston Red Sox pitchers are shown below. (a) Assuming this is a random sample of major league pitchers, "
        "at the 5 percent level of significance does this sample show that the true mean age of all American League pitchers is over 30 years? "
        "State your hypotheses and decision rule and show all work. (b) If there is a difference, is it important? "
        "(c) Find the $p$-value and interpret it. (Data are from http://boston.redsox.mlb.com.)</p>"
        "<table>"
        "<tr><th>Pitcher</th><th>Age</th><th>Pitcher</th><th>Age</th><th>Pitcher</th><th>Age</th><th>Pitcher</th><th>Age</th></tr>"
        "<tr><td>Bard</td><td>24</td><td>Lester</td><td>25</td><td>Okajima</td><td>34</td><td>Ramirez</td><td>28</td></tr>"
        "<tr><td>Beckett</td><td>29</td><td>Masterson</td><td>24</td><td>Papelbon</td><td>29</td><td>Saito</td><td>39</td></tr>"
        "<tr><td>Delcarmen</td><td>27</td><td>Matsuzaka</td><td>29</td><td>Penny</td><td>31</td><td>Wakefield</td><td>43</td></tr>"
        "</table>"
    ),
    "ch09-doane-9.94": (
        "<p>A digital camcorder repair service has set a goal not to exceed an average of 5 working days from the time the unit is brought in "
        "to the time repairs are completed. A random sample of 12 repair records showed the following repair times (in days): "
        "9, 2, 5, 1, 5, 4, 7, 5, 11, 3, 7, 2. At $\\alpha = 0.05$, is the goal being met?</p>"
    ),
    "ch09-doane-9.96": (
        "<p>Beer shelf life is a problem for brewers and distributors because when beer is stored at room temperature, its flavor deteriorates. "
        "When the average furfuryl ether content reaches $6\\;\\mu\\text{g}$ per liter, a typical consumer begins to taste an unpleasant chemical flavor. "
        "(a) At $\\alpha = 0.05$, would the following sample of 12 randomly chosen bottles stored for a month convince you that the mean furfuryl "
        "ether content exceeds the taste threshold? (b) What is the $p$-value?</p>"
        "<table>"
        "<tr><td>6.53</td><td>5.68</td><td>8.10</td><td>7.50</td><td>6.32</td><td>8.75</td></tr>"
        "<tr><td>5.98</td><td>7.50</td><td>5.01</td><td>5.95</td><td>6.40</td><td>7.02</td></tr>"
        "</table>"
    ),
    "ch09-doane-9.101": (
        "<p>An automaker states that its cars equipped with electronic fuel injection and computerized engine controls will start on the first try "
        "(hot or cold) 99 percent of the time. A survey of 100 new car owners revealed that 3 had not started on the first try during a recent cold snap. "
        "(a) At $\\alpha = 0.025$, does this demonstrate that the automaker’s claim is incorrect? "
        "(b) Calculate the $p$-value and interpret it. Hint: Use MINITAB, or use Excel to calculate the cumulative binomial probability "
        "$P(X \\ge 3 \\mid n = 100,\\; \\pi = 0.01) = 1 - P(X \\le 2 \\mid n = 100,\\; \\pi = 0.01)$.</p>"
    ),
    "ch09-doane-9.102": (
        "<p>A quality standard says that no more than 2 percent of the eggs sold in a store may be cracked (not broken, just cracked). "
        "In 3 cartons (12 eggs each carton), 2 eggs are cracked. (a) At the $0.10$ level of significance, does this prove that the standard is exceeded? "
        "(b) Calculate a $p$-value for the observed sample result. Hint: Use Excel to calculate the binomial probability "
        "$P(X \\ge 2 \\mid n = 36,\\; \\pi = 0.02) = 1 - P(X \\le 1 \\mid n = 36,\\; \\pi = 0.02)$.</p>"
    ),
    "ch09-doane-9.104": (
        "<p>The historical on-time percentage for Amtrak’s Sunset Limited is 10 percent. In July, the train was on time 0 times in 31 runs. "
        "At the $0.10$ level of significance, has the on-time percentage fallen? Explain clearly. "
        "Hint: Use Excel to calculate the cumulative binomial probability $P(X \\le 0 \\mid n = 31,\\; \\pi = 0.10)$.</p>"
    ),
    "ch09-doane-9.108": (
        "<p>Is this sample of 25 exam scores inconsistent with the hypothesis that the true variance is 64 (i.e., $\\sigma = 8$)? "
        "Use the 5 percent level of significance in a two-tailed test. Show all steps, including the hypotheses and critical values from Appendix E.</p>"
        "<table>"
        "<tr><td>80</td><td>79</td><td>69</td><td>71</td><td>74</td></tr>"
        "<tr><td>73</td><td>77</td><td>75</td><td>65</td><td>52</td></tr>"
        "<tr><td>81</td><td>84</td><td>84</td><td>79</td><td>70</td></tr>"
        "<tr><td>78</td><td>62</td><td>77</td><td>68</td><td>77</td></tr>"
        "<tr><td>88</td><td>70</td><td>75</td><td>85</td><td>84</td></tr>"
        "</table>"
    ),
    "ch09-doane-9.109": (
        "<p>Hammermill Premium Inkjet 24 lb. paper has a specified brightness of 106. "
        "(a) At $\\alpha = 0.005$, does this sample of 24 randomly chosen test sheets from a day’s production run show that the mean brightness exceeds the specification? "
        "(b) Does the sample show that $\\sigma^2 &lt; 0.0025$? State the hypotheses and critical value for the left-tailed test from Appendix E.</p>"
        "<table>"
        "<tr><td>106.98</td><td>107.02</td><td>106.99</td><td>106.98</td><td>107.06</td><td>107.05</td><td>107.03</td><td>107.04</td></tr>"
        "<tr><td>107.01</td><td>107.00</td><td>107.02</td><td>107.04</td><td>107.00</td><td>106.98</td><td>106.91</td><td>106.93</td></tr>"
        "<tr><td>107.01</td><td>106.98</td><td>106.97</td><td>106.99</td><td>106.94</td><td>106.98</td><td>107.03</td><td>106.98</td></tr>"
        "</table>"
    ),
}


def _escape_angle_brackets_inside_math(html: str) -> str:
    """Replace raw '<' and '>' inside $...$ and $$...$$ with '&lt;' / '&gt;' so HTML5 never eats '<X'."""
    cur_span = '<span class="currency">$</span>'
    protected = html.replace(cur_span, "@@CUR_SPAN@@")

    def fix_disp(m: re.Match[str]) -> str:
        inner = m.group(1).replace("<", "&lt;").replace(">", "&gt;")
        return f"$${inner}$$"

    protected = re.sub(r"\$\$(.*?)\$\$", fix_disp, protected, flags=re.S)

    parts = protected.split("$")
    for idx in range(1, len(parts), 2):
        parts[idx] = parts[idx].replace("<", "&lt;").replace(">", "&gt;")
    return "$".join(parts).replace("@@CUR_SPAN@@", cur_span)


def _typeset_prose_unicode_math(html: str) -> str:
    """Wrap remaining plain-text Greek/math expressions outside $...$ and <code>...</code> in KaTeX."""
    cur_span = '<span class="currency">$</span>'
    work = html.replace(cur_span, "@@CUR_SPAN@@")

    # Temporarily stash existing $...$, $$...$$, and <code>...</code>
    stashed: list[str] = []

    def stash(m: re.Match[str]) -> str:
        stashed.append(m.group(0))
        return f"@@STASH_{len(stashed)-1}@@"

    work = re.sub(r"\$\$.*?\$\$|\$.*?\$|<code>.*?</code>", stash, work, flags=re.S)

    replacements = [
        (r"\(µ\s*±\s*2σ\)", r"($\\mu \\pm 2\\sigma$)"),
        (r"\(π\)", r"($\\pi$)"),
        (r"α\s*=\s*(\.?\d+)", r"$\\alpha = \1$"),
        (r"µ\s*=\s*([\d,]+(?:\.\d+)?)", r"$\\mu = \1$"),
        (r"σ\s*=\s*([\d,]+(?:\.\d+)?)", r"$\\sigma = \1$"),
        (r"π\s*=\s*(\.?\d+)", r"$\\pi = \1$"),
        (r"±(\.?\d+(?:\.\d+)?%?)", lambda m: f"$\\pm {m.group(1).replace('%', r'\\%')}$"),
        (r"±(@@CUR_SPAN@@)", r"$\\pm$\1"),
        (r"\bU\((\d+),\s*(\d+)\)", r"$U(\1, \2)$"),
        (r"\bN\(([\d,]+),\s*([\d,]+)\)", r"$N(\1, \2)$"),
        (r"\bT\(([\d,]+),\s*([\d,]+),\s*([\d,]+)\)", r"$T(\1, \2, \3)$"),
        (r"(?<![A-Za-z\\])µ(?![A-Za-z])", r"$\\mu$"),
        (r"(?<![A-Za-z\\])β(?![A-Za-z])", r"$\\beta$"),
        (r"(?<![A-Za-z\\])σ(?![A-Za-z])", r"$\\sigma$"),
        (r"(?<![A-Za-z\\])π(?![A-Za-z])", r"$\\pi$"),
    ]
    for pat, rep in replacements:
        work = re.sub(pat, rep, work)

    for i, orig in enumerate(stashed):
        work = work.replace(f"@@STASH_{i}@@", orig)
    return work.replace("@@CUR_SPAN@@", cur_span)


def polish_all() -> None:
    files = sorted(glob.glob(str(ROOT / "data" / "statistics-for-business" / "ch*.json")))
    total = 0
    for fp in files:
        path = Path(fp)
        data = json.loads(path.read_text(encoding="utf-8"))
        for q in data:
            total += 1
            qid = q["id"]

            # 1. Unify sectionTopic (drop '(Slide LX)')
            q["sectionTopic"] = re.sub(r"\s*\(Slide L\d+\)\s*$", "", q["sectionTopic"]).strip()

            # 2. Apply exact table / text overrides
            if qid in EXACT_QHTML_OVERRIDES:
                q["questionHtml"] = EXACT_QHTML_OVERRIDES[qid]

            # 3. Fix 6.62 currency-inside-math bug in stepsHtml
            if qid == "ch06-doane-6.62":
                q["solution"]["stepsHtml"] = (
                    "<p>Xác suất tử vong trong năm là $1 - 0.99863 = 0.00137$. "
                    "Để hòa vốn (break even), phí bảo hiểm phải bằng chi trả kỳ vọng: "
                    '$1,000,000 \\times 0.00137 =$ <span class="currency">$</span>1,370.</p>'
                )

            # 4. Typeset remaining plain-text Unicode math in questionHtml and escape < / > inside math
            q["questionHtml"] = _typeset_prose_unicode_math(q["questionHtml"])
            q["questionHtml"] = _escape_angle_brackets_inside_math(q["questionHtml"])
            q["solution"]["stepsHtml"] = _escape_angle_brackets_inside_math(q["solution"]["stepsHtml"])

        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Polished {path.name} ({len(data)} questions)")
    print(f"Total polished: {total} questions.")


if __name__ == "__main__":
    polish_all()
