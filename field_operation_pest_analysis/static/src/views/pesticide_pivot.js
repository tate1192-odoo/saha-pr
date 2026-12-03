import { registry } from "@web/core/registry";
import { PivotModel } from "@web/views/pivot/pivot_model";
import { pivotView } from "@web/views/pivot/pivot_view";

export class PesticidePivotModel extends PivotModel {
    getTable() {
        const table = super.getTable();
        const leafDepth = this.metaData.fullRowGroupBys.length;
        // A quantity sum is meaningful only at the product/UoM leaf. Remove the
        // root row and blank subtotals above the active leaf depth, which mix units.
        return {
            ...table,
            rows: table.rows
                .filter((row) => row.groupId[0].length)
                .map((row) =>
                    row.groupId[0].length < leafDepth
                        ? {
                              ...row,
                              subGroupMeasurements: row.subGroupMeasurements.map(
                                  (cell) => ({ ...cell, value: undefined })
                              ),
                          }
                        : row
                ),
        };
    }
}

registry.category("views").add("pest_pesticide_pivot", {
    ...pivotView,
    Model: PesticidePivotModel,
});
