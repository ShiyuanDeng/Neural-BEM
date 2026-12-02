"""Activity 37: checks of the review fixes. Manufactured numbers only: no fit, no measured value, no release file."""
import numpy as np

from experiments.test_measured_fresnel_targets import check_release_frame as C
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import report as P
from experiments.test_measured_fresnel_targets import truth as T

FIT, OTHER, NONE = "the fit leads", "the comparator leads", "no clear difference"


def rows(values, registered=None, method="m", target="FoamDielInt"):
    return {t: dict(method=method, target=target, case=f"{target}_tx{t:02d}", failed="False", image_error=v,
                    image_error_registered=(registered or values)[t-1], area_error_strongest=v, area_error_whole=v)
            for t, v in enumerate(values, 1)}


def test_a_lead_stands_only_if_both_readings_give_it():
    table = {(FIT, FIT): FIT, (OTHER, OTHER): OTHER, (NONE, NONE): NONE, (FIT, NONE): "unresolved", (NONE, FIT): "unresolved",
             (FIT, OTHER): "unresolved", (OTHER, FIT): "unresolved", (OTHER, NONE): "unresolved", (NONE, OTHER): "unresolved",
             ("numbers only", "numbers only"): "numbers only"}
    assert all(P.verdict(*pair) == expected for pair, expected in table.items())


def test_the_rule_needs_seven_of_eight_and_thirteen_of_eighteen():
    fit = rows([.4]*8)
    assert P.call(fit, rows([.5]*7+[.3]), "image_error")[0] == FIT
    assert P.call(fit, rows([.5]*6+[.3, .3]), "image_error")[0] == NONE
    assert P.call(fit, rows([.3]*8), "image_error")[0] == OTHER
    assert P.call(rows([.4]*18), rows([.5]*13+[.3]*5), "image_error")[0] == FIT
    assert P.call(rows([.4]*18), rows([.5]*12+[.3]*6), "image_error")[0] == NONE
    assert P.call(rows([.4]), rows([.5]), "image_error")[0] == "numbers only"


def test_a_lead_on_the_main_reading_alone_is_unresolved():
    fit, other = rows([.4]*8), rows([.5]*8, registered=[.5]*6+[.3, .3])
    primary, registered = P.call(fit, other, "image_error")[0], P.call(fit, other, "image_error_registered")[0]
    assert (primary, registered) == (FIT, NONE) and P.verdict(primary, registered) == "unresolved"


def test_means_are_by_group_and_never_over_all_rows():
    scored = list(rows([.2]*8, method="boundary_fit").values())+list(rows([.6]*8, method="boundary_fit", target="FoamDielExt").values())
    group = {r["case"]: "not_touching" if r["target"] == "FoamDielInt" else "touching" for r in scored}
    out = P.means(scored, lambda r: group[r["case"]])
    assert set(out) == {"not_touching", "touching"}
    assert abs(out["not_touching"]["boundary_fit"]["image_error"]["mean"]-.2) < 1e-12
    assert abs(out["touching"]["boundary_fit"]["image_error"]["mean"]-.6) < 1e-12 and out["touching"]["boundary_fit"]["rows"] == 8


def test_frame_check_places_by_coordinates_and_sees_a_mirror():
    grid_x, grid_y = R.grid_axes()
    x_dom, y_dom = np.meshgrid(grid_x, grid_y)                       # [row, column], the release's layout
    truth = T.raster(T.PUBLISHED["FoamDielExt"])
    image, off = C.placed(truth, x_dom.astype(np.float32), y_dom.astype(np.float32))
    assert off < C.GRID_TOLERANCE_M and np.array_equal(image, truth)
    # the same picture stored transposed, with its coordinates: placing by coordinates undoes the storage order
    image, _ = C.placed(truth.T, x_dom.T, y_dom.T)
    assert np.array_equal(image, truth)
    # a frame mirrored in x fails the 5% limit by a wide margin
    mirrored, _ = C.placed(truth, -x_dom, y_dom)
    assert (np.abs(mirrored-truth) > 1e-6).sum() > C.PIXEL_LIMIT*(truth > 1.).sum()*4
    assert C.placed(truth, 1.01*x_dom, y_dom)[0] is None             # another grid is refused
