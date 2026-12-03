import { expect, test } from "@odoo/hoot";
import { queryAll, queryAllTexts } from "@odoo/hoot-dom";
import { defineMailModels } from "@mail/../tests/mail_test_helpers";
import { defineModels, fields, models, mountView } from "@web/../tests/web_test_helpers";
import { getGraphModelMetaData, setupChartJsForTests } from "@web/../tests/views/graph/graph_test_helpers";

class Product extends models.Model {
    _name = "product.product";

    name = fields.Char();

    _records = [
        { id: 1, name: "Pesticide A" },
        { id: 2, name: "Pesticide B" },
    ];
}

class Uom extends models.Model {
    _name = "uom.uom";

    name = fields.Char();

    _records = [
        { id: 1, name: "ml" },
        { id: 2, name: "L" },
    ];
}

class Pesticide extends models.Model {
    _name = "field.operation.pesticide";

    product_id = fields.Many2one({ relation: "product.product" });
    product_uom = fields.Many2one({ relation: "uom.uom" });
    report_date = fields.Date();
    product_qty = fields.Float({ aggregator: "sum" });

    _records = [
        {
            id: 1,
            product_id: 1,
            product_uom: 1,
            report_date: "2026-10-01",
            product_qty: 500.0,
        },
        {
            id: 2,
            product_id: 1,
            product_uom: 2,
            report_date: "2026-10-01",
            product_qty: 1.0,
        },
        {
            id: 3,
            product_id: 2,
            product_uom: 2,
            report_date: "2026-10-02",
            product_qty: 2.0,
        },
    ];
}

class PestType extends models.Model {
    _name = "field.operation.pest.type";

    name = fields.Char();

    _records = [{ id: 1, name: "Fare" }];
}

class Operation extends models.Model {
    _name = "field.operation";

    report_date = fields.Date();
    pest_type_ids = fields.Many2many({ relation: "field.operation.pest.type" });
    pesticide_line_count = fields.Integer({ aggregator: "sum" });

    _records = [
        {
            id: 1,
            report_date: "2026-10-01",
            pest_type_ids: [1],
            pesticide_line_count: 2,
        },
    ];
}

defineModels([Product, Uom, Pesticide, PestType, Operation]);
defineMailModels();
setupChartJsForTests();

test.tags("desktop");
test("pesticide pivot hides the cross-UoM grand total", async () => {
    await mountView({
        type: "pivot",
        resModel: "field.operation.pesticide",
        arch: `
            <pivot js_class="pest_pesticide_pivot">
                <field name="product_id" type="row"/>
                <field name="product_uom" type="row"/>
                <field name="report_date" type="col" interval="month"/>
                <field name="product_qty" type="measure"/>
            </pivot>`,
        searchViewId: false,
    });

    expect(queryAllTexts(".o_pivot tbody th")).not.toInclude("Total");
    expect(queryAllTexts(".o_pivot tbody th")).toInclude("Pesticide A");
    expect(queryAllTexts(".o_pivot tbody th")).toInclude("ml");
    expect(queryAllTexts(".o_pivot tbody th")).toInclude("Pesticide B");
    expect(queryAllTexts(".o_pivot tbody th")).toInclude("L");
    const quantities = queryAllTexts(".o_pivot_cell_value .o_value");
    expect(quantities.some((value) => value.includes("500"))).toBe(true);
    expect(quantities.some((value) => value.includes("1"))).toBe(true);
    expect(quantities.some((value) => value.includes("501"))).toBe(false);

    const productRow = queryAll(".o_pivot tbody tr").find(
        (row) => row.querySelector("th")?.textContent.trim() === "Pesticide A"
    );
    expect(Boolean(productRow)).toBe(true);
    const productCells = [...productRow.querySelectorAll("td.o_pivot_cell_value")];
    expect(productCells.length > 0).toBe(true);
    expect(productCells.every((cell) => !cell.querySelector(".o_value"))).toBe(true);
});

test.tags("desktop");
test("pest analysis pivot loads with the built-in count measure", async () => {
    await mountView({
        type: "pivot",
        resModel: "field.operation",
        arch: `
            <pivot display_quantity="1">
                <field name="pest_type_ids" type="row"/>
                <field name="report_date" type="col" interval="month"/>
                <field name="pesticide_line_count" type="measure"/>
            </pivot>`,
        context: {
            pivot_measures: ["pesticide_line_count", "__count__"],
            pivot_row_groupby: ["pest_type_ids"],
            pivot_column_groupby: ["report_date:month"],
        },
        searchViewId: false,
    });

    expect(queryAllTexts(".o_pivot tbody th")).toInclude("Fare");
    expect(queryAllTexts(".o_pivot tbody th")).toInclude("Total");
    const measures = queryAllTexts(".o_pivot_cell_value .o_value");
    expect(measures).toInclude("1");
    expect(measures).toInclude("2");
});

test.tags("desktop");
test("pest analysis graph loads with the built-in count measure", async () => {
    const view = await mountView({
        type: "graph",
        resModel: "field.operation",
        arch: `
            <graph type="bar">
                <field name="report_date" interval="month"/>
                <field name="pest_type_ids"/>
            </graph>`,
        context: {
            graph_measure: "__count__",
            graph_groupbys: ["report_date:month", "pest_type_ids"],
        },
        searchViewId: false,
    });

    expect(".o_graph_canvas_container canvas").toHaveCount(1);
    const { measure } = getGraphModelMetaData(view);
    expect(measure).toBe("__count");
});
