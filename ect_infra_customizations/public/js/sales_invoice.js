
// ==============================================================
// ENHANCED: custom_payment_abs – Show Totals (Mobilization + Running + Grand)
// ==============================================================
function refresh_payment_abs_with_totals(frm) {
  const field = frm.get_field("custom_payment_abs");
  if (!field || !field.grid) return;

  const $wrapper = field.grid.wrapper;

  // ALWAYS remove any existing totals first to prevent duplicates
  $wrapper.find('.custom-payment-totals').remove();

  // If no data, just clean up and exit
  if (!frm.doc.custom_payment_abs || frm.doc.custom_payment_abs.length === 0) {
    return;
  }

  let mob_total = 0;
  let running_total = 0;

  frm.doc.custom_payment_abs.forEach(row => {
    const amt = flt(row.payment_received || 0);
    if (row.type === "Mobilization Advance") {
      mob_total += amt;
    } else if (row.type === "Running Bill") {
      running_total += amt;
    }
  });

  const grand_total = mob_total + running_total;

  // Conditional rows – only show if amount > 0
  const mobRow = mob_total > 0 ? `
    <div class="d-flex justify-content-between align-items-center py-2" style="background:#e3f2fd; font-weight:bold; border-top:3px double #333;">
      <div>Mobilization Advance Total :</div>
      <div>${format_currency(mob_total)}</div>
    </div>` : "";

  const runRow = running_total > 0 ? `
    <div class="d-flex justify-content-between align-items-center py-2" style="background:#fff3e0; font-weight:bold;">
      <div>Running Bill Total :</div>
      <div>${format_currency(running_total)}</div>
    </div>` : "";

  const grandRow = `
    <div class="d-flex justify-content-between align-items-center py-3 mt-3" style="background:#d0f0c8; font-weight:bold; font-size:1.1em; border-top:3px double #333; border-bottom:3px double #333;">
      <div>Grand Total :</div>
      <div>${format_currency(grand_total)}</div>
    </div>`;

  // Append new totals section
  $(`<div class="custom-payment-totals" style="margin-top:20px; padding:12px; background:#f8f9fa; border-radius:8px; border:1px solid #dee2e6;">
    ${mobRow}
    ${runRow}
    ${grandRow}
  </div>`).appendTo($wrapper);
}


function update_discount_and_grand_total(frm) {
  const invoice_table = frm.doc.custom_invoice || [];

  if (invoice_table.length < 12) {
    console.warn("Invoice table not fully populated yet");
    return;
  }

  // Get "TOTAL Value of Work Executed (Including GST)" - index 5
  const total_with_gst_row = invoice_table[5];
  const total_with_gst = flt(total_with_gst_row?.amount || 0);

  // Get "Net Payable Amount" - index 11
  const net_payable_row = invoice_table[11];
  const net_payable = flt(net_payable_row?.amount || 0);

  // Calculate discount (difference between total with GST and net payable)
  const discount_amt = total_with_gst - net_payable;

  console.log(`
    ═══════════════════════════════════════════
    DISCOUNT & GRAND TOTAL CALCULATION
    ═══════════════════════════════════════════
    Total with GST: ${format_currency(total_with_gst)}
    Net Payable:    ${format_currency(net_payable)}
    Discount:       ${format_currency(discount_amt)}
    ═══════════════════════════════════════════
  `);

  // ✅ SET DISCOUNT (only if positive difference exists)
  if (discount_amt > 0 && total_with_gst > 0) {
    frm.set_value("apply_discount_on", "Grand Total");
    frm.set_value("discount_amount", discount_amt);
  } else {
    frm.set_value("discount_amount", 0);
  }

  // ✅ SET GRAND TOTAL TO NET PAYABLE AMOUNT
  frm.set_value("grand_total", net_payable);
  frm.set_value("base_grand_total", net_payable);
  frm.set_value("rounded_total", Math.round(net_payable));
  frm.set_value("base_rounded_total", Math.round(net_payable));
  frm.set_value("outstanding_amount", net_payable);

  // Prevent standard calculation from overriding
  frm.doc.ignore_pricing_rule = 1;

  // Refresh fields to show updated values
  frm.refresh_field("discount_amount");
  frm.refresh_field("grand_total");
  frm.refresh_field("base_grand_total");
  frm.refresh_field("rounded_total");
  frm.refresh_field("base_rounded_total");
  frm.refresh_field("outstanding_amount");

  console.log(`✅ Discount updated: ${format_currency(discount_amt)}`);
  console.log(`✅ Grand Total set to: ${format_currency(net_payable)}`);
}


frappe.ui.form.on("Sales Invoice", {
  onload: function (frm) {
    frm._iow_generated = false;
    frm._items_updated = false;
    frm._invoice_rendered = false; // ← ADD THIS LINE
    frm._previous_abs_loaded = false;  // ← Add this
    frm._loading_boq = false;


    // ✅ ADD THIS BLOCK:
    if (!frm.doc.__islocal) {
      setTimeout(() => restore_gst_percentages_on_load(frm), 800);
    }

    if (!frm.doc.__islocal && frm.doc.docstatus === 1) {
      setTimeout(() => load_payment_details_from_latest_payment_entry(frm), 1000);
    }

    setTimeout(() => {
      highlight_edited_measurement_rows(frm);
      highlight_iow_abs_rows(frm);
    }, 1500);
  },

  custom_project_code: function (frm) {
    frm.clear_table("items");

    if (frm.doc.custom_project_code) {
      frm.set_query("custom_boq_list", function () {
        return {
          filters: {
            custom_code: frm.doc.custom_job_code,
            // docstatus: 1,
          },
        };
      });
    }
  },

  custom_boq_list: function (frm) {
    // PREVENT DOUBLE EXECUTION
    if (frm._loading_boq) return;
    frm._loading_boq = true;

    // CLEAR EVERYTHING FIRST — ONLY ONCE!
    ["custom_boq_detail", "custom_purchase_invoice_measurement_entry", "custom_iow_abs",
      "custom_invoice", "custom_payment_abs", "items"].forEach(t => frm.clear_table(t));

    const project_code = frm.doc.custom_job_code || frm.doc.custom_project_code || "";
    if (!project_code) {
      frappe.msgprint("Project Code is missing.");
      frm.set_value("custom_boq_list", null);
      frm._loading_boq = false;
      return;
    }

    // FIND LATEST SUBMITTED Revise Budget Sales
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Revise Budget Sales",
        filters: [
          ["project_code", "like", `%${project_code}%`],
          // ["docstatus", "=", 1]
        ],
        fields: ["name"],
        order_by: "modified desc",
        limit_page_length: 1
      },
      callback: function (r) {
        if (!r.message || !r.message.length) {
          frappe.msgprint({
            title: "No Submitted Revise Budget",
            message: `No <b>Submitted</b> Revise Budget Sales found for:<br><b>${project_code}</b>`,
            indicator: "red"
          });
          frm.set_value("custom_boq_list", null);
          frm._loading_boq = false;
          return;
        }

        const latest_name = r.message[0].name;

        // BLOCK RECURSIVE CALL — only proceed if it's the correct one
        if (frm.doc.custom_boq_list !== latest_name) {
          frm.set_value("custom_boq_list", latest_name);
          frappe.show_alert(`Auto-selected latest: <b>${latest_name}</b>`, "green");
          frm._loading_boq = false;
          return; // Let it re-trigger ONCE with correct name
        }

        // NOW LOAD THE BOQ — THIS RUNS ONLY ONCE
        frappe.model.with_doc("Revise Budget Sales", latest_name, () => {
          const doc = frappe.get_doc("Revise Budget Sales", latest_name);
          const boq = doc.boq_detail || [];

          if (!boq.length) {
            frappe.msgprint("BOQ Detail is empty.");
            frm._loading_boq = false;
            return;
          }

          // POPULATE ONCE ONLY
          boq.forEach(d => {
            // const qty = flt(d.quantity);
            // const rate = flt(d.rate);
            // const basic = qty * rate;
            // const gst = flt(d.gst_rate || 0);
            // const net = basic * (1 + gst / 100);

            frm.add_child("custom_boq_detail", {
              boq_type: d.boq_type || "",
              boq_name: d.boq_name || "",
              cost_family_codename: d.cost_family_codename || "",
              boq_no: d.boq_no,
              short_specification: d.short_specification || "",
              units: d.uom || "Nos",
              quantityi: d.total_quantity || d.quantityi,
              sales_ratei: d.sales_ratei_basic || d.sales_ratei,
              sales_amount_basic_i: d.sales_amount_basic_i,
              gsti: d.gsti,
              gst_ratei: d.gst_ratei,
              net_amounti: d.net_amounti,
              items: d.items || ""
            });

            frm.add_child("custom_purchase_invoice_measurement_entry", {
              type: d.is_cos ? "COS" : "BOQ",
              boq_no: d.boq_no,
              boq_short_name: d.boq_name,
              cost_family_code: d.cost_family_codename,
              descriptions: d.description || d.short_specification,
              uom: d.uom || "Nos",
              items: d.items,
              quantity: d.total_quantity || d.quantityi,
              rate: d.sales_ratei_basic || d.sales_ratei,
              boq_reference: d.name,
              previous_bill_qty: 0,
              nos: 0, length: 0, breath: 0, depth: 0,
              total_qty: 0,
              cumulative_bill_qty: 0,
              is_edited: 0
            });
          });

          frm.refresh_field("custom_boq_detail");
          frm.refresh_field("custom_purchase_invoice_measurement_entry");



          // ALL CALCULATIONS
          frappe.run_serially([
            () => load_previous_bill_quantities(frm),
            () => generate_iow_abs_data(frm),
            () => calculate_total_net_amount(frm),
            // () => populate_payment_abstract(frm),
            () => populate_general_abstract_from_template(frm),
            () => populate_invoice_table(frm),
            () => calculate_invoice_table(frm),
            () => highlight_edited_measurement_rows(frm),
            () => update_sales_invoice_items(frm),
            () => populate_previous_bill_in_payment_abstract(frm),
            () => load_payment_details_from_latest_payment_entry(frm),
            () => frappe.show_alert(`Loaded ${boq.length} BOQ items from latest Revise Budget`, "green")
          ]);

          reorder_measurement_table_with_cos_at_bottom(frm);  // ← NEW: Separate COS visually
          style_general_abstract_headers(frm)

          frm._loading_boq = false;
        });
      }
    });
  },

  refresh: function (frm) {
    // CRITICAL FIX: Stop all heavy logic if document is saved and clean
    if (!frm.doc.__islocal && !frm.is_dirty()) {
      // Only UI tweaks allowed
      $(
        "[data-fieldname='custom_purchase_invoice_general_abstract'] .row-index"
      ).css("pointer-events", "none");
      $(".btn.btn-default.ellipsis, .inner-group-button.show").hide();

      setTimeout(() => style_general_abstract_headers(frm), 600);

      // ← ALWAYS show payment totals for submitted documents
      setTimeout(() => refresh_payment_abs_with_totals(frm), 800);

      setTimeout(() => restore_gst_percentages_on_load(frm), 500);

      setTimeout(() => frm.trigger('update_discount_from_invoice_table', true), 500);

      // setTimeout(() => auto_calculate_gst_percentages(frm), 700);

      return;
    }

    // ✅ FIX: Also add to the general refresh flow
    setTimeout(() => {
      calculate_invoice_table(frm);
      // auto_calculate_gst_percentages(frm); // ← Add this line
    }, 1000);

    setTimeout(() => frm.trigger('update_discount_from_invoice_table', true), 1200);


    setTimeout(() => {
      const invoice_grid = frm.get_field("custom_invoice")?.grid;
      if (invoice_grid?.wrapper) {
        invoice_grid.wrapper.on("show", () => {
          console.log("Invoice tab opened → refreshing summary");
          calculate_invoice_table(frm);
        });
      }

      // Also on any change in abstract or measurement
      [
        "custom_purchase_invoice_general_abstract",
        "custom_purchase_invoice_measurement_entry",
      ].forEach((fieldname) => {
        frm.fields_dict[fieldname]?.grid?.wrapper?.on("change blur", () => {
          setTimeout(() => calculate_invoice_table(frm), 600);
        });
      });
    }, 1000);

    // Only Authorized Projects
    frm.set_query("custom_project_code", () => ({
      filters: { status: "Authorized" },
    }));

    // frm.set_query("custom_boq_list", () => ({  
    //   filters: {
    //     job_code: frm.doc.custom_project_code,
    //     status: "Authorized",
    //   }
    // }));

    // frm.set_query("custom_boq_list", function (doc) {
    //   return {
    //     filters: [
    //       ["BOQ List", "job_code", "=", frm.doc.custom_project_code || ""],
    //       ["BOQ List", "status", "=", "Authorized"],
    //     ]
    //   };
    // });

    // Set query for Revise Budget Sales only
    frm.set_query("custom_boq_list", function () {
      const pc = frm.doc.custom_job_code || frm.doc.custom_project_code || "";
      if (!pc) return { filters: { name: ["in", [""]] } }; // no results

      return {
        filters: [
          ["Revise Budget Sales", "project_code", "like", `%${pc}%`],
          // ["Revise Budget Sales", "docstatus", "=", 1]
        ],
        order_by: "modified desc"
      };
    });

    // Only Authorized (Submitted) BOQ Lists
    // frm.set_query("custom_boq_list", () => ({
    //   filters: { docstatus: 1 },
    // }));

    $(
      "[data-fieldname='custom_purchase_invoice_general_abstract'] .row-index"
    ).css("pointer-events", "none");
    $(".btn.btn-default.ellipsis, .inner-group-button.show").hide();

    // Run only once when saved document loads (first time)
    if (
      !frm.doc.__islocal &&
      frm.doc.custom_boq_list &&
      frm.doc.customer &&
      !frm._iow_generated
    ) {
      setTimeout(() => {
        generate_iow_abs_data(frm);
        update_sales_invoice_items(frm);
        calculate_total_net_amount(frm);
        frm._iow_generated = true;
        frm._items_updated = true;
      }, 800);
    }

    setTimeout(() => {
      calculate_invoice_table(frm);
    }, 1000);

    setTimeout(() => frm.trigger('update_discount_from_invoice_table', true), 1200);

    frm.add_custom_button("Bill", function () {
      frm.clear_table("custom_boq_details_client_bill");
      if (!frm.doc.custom_boq_list) return;

      frappe.call({
        method:
          "ect_infra_customizations.ect_infra_customizations.api.get_previous_client_bill",
        args: { boq: frm.doc.custom_boq_list },
        async: false,
        callback: function (res) {
          (res.message || []).forEach(function (d) {
            frm.add_child("custom_boq_details_client_bill", {
              boq_no: d.custom_boq_list,
              bill_no: d.name,
              bill_amount: d.grand_total,
              client_invoice_no: d.custom_client_invoice_no,
              client_invoice_amount: d.custom_client_invoice_amount,
            });
          });
          frm.refresh_field("custom_boq_details_client_bill");
        },
      });

      frappe.call({
        method:
          "ect_infra_customizations.ect_infra_customizations.api.previous_bill_amount",
        args: { boq: frm.doc.custom_boq_list },
        async: false,
        callback: function (res) {
          const values = res.message || [];
          const table = frm.doc.custom_purchase_invoice_general_abstract || [];
          values.forEach(function (v, i) {
            if (table[i]) {
              table[i].previous_bill = v.total;
              table[i].total_value_upto_this_bill =
                flt(table[i].current_bill) + flt(v.total);
            }
          });
          frm.refresh_field("custom_purchase_invoice_general_abstract");
          calculate_total_net_amount(frm);
        },
      });
    });

    const state = frm.doc.workflow_state;
    const actions = {
      "Waiting For Approval": "create_client_bill_register",
      Rejected: "set_rejected_client_bill",
      Resent: "set_resent_client_bill",
      Authorized: "set_approved_client_bill",
    };
    if (actions[state]) {
      frappe.call({
        method:
          "ect_infra_customizations.ect_infra_customizations.api." +
          actions[state],
        args: { docname: frm.doc.name, creator: frm.doc.owner },
        callback: function () { },
      });
    }

    if (frm.doc.customer && !frm.doc.__islocal) {
      frappe.after_ajax(() => {
        generate_iow_abs_data(frm);
        update_sales_invoice_items(frm);
      });
    }

    // if (frm.doc.custom_boq_list && !frm._payment_abs_loaded) {
    //   setTimeout(() => {
    //     load_custom_payment_abs_from_last_payment_entry(frm);
    //     frm._payment_abs_loaded = true;
    //   }, 1000);
    // }

    // Re-apply highlights when form loads (especially after submit)
    if (!frm.is_new()) {
      setTimeout(() => {
        highlight_edited_measurement_rows(frm);
        highlight_iow_abs_rows(frm);
      }, 1000);
    }

    setTimeout(() => {
      reorder_measurement_table_with_cos_at_bottom(frm);
    }, 1200);

    // Always sync items when form loads/refreshes (if measurements exist)
    if (frm.doc.custom_purchase_invoice_measurement_entry?.length > 0 && frm.doc.customer) {
      setTimeout(() => update_sales_invoice_items(frm), 1000);
    }

    // === NEW: Re-calculate Invoice Table when its tab is opened ===
    const invoice_field = frm.get_field("custom_invoice");
    if (invoice_field && invoice_field.grid) {
      // Listen for tab switch or grid render
      invoice_field.grid.wrapper.on("show", function () {
        setTimeout(() => {
          console.log("Invoice tab opened – recalculating...");
          calculate_invoice_table(frm);
        }, 300);
      });

      // Also trigger when grid rows are rendered
      invoice_field.grid.on_row_render = function (row) {
        setTimeout(() => {
          calculate_invoice_table(frm);
        }, 500);
      };
    }

    // if (frm.doc.docstatus === 1) {
    //   setTimeout(() => load_own_invoice_payments(frm), 1000);
    // }

    // Hide standard taxes table and totals if submitted
    if (frm.doc.docstatus === 1) {
      frm.get_field("taxes_and_charges").$wrapper.hide();
      frm.get_field("taxes").$wrapper.hide();
      frm.get_field("total_taxes_and_charges").$wrapper.hide();
    }

    // ALWAYS sync discount on refresh (for saved/submitted docs)
    if (!frm.doc.__islocal) {
      setTimeout(() => update_discount_and_grand_total(frm), 800);
    }

    // ✅ FIX: Recalculate GST percentages on refresh for saved documents
    //setTimeout(() => auto_calculate_gst_percentages(frm), 700);

    if (!frm.doc.__islocal && frm.doc.docstatus === 1) {
      setTimeout(() => load_payment_details_from_latest_payment_entry(frm), 1000);
    }

    setTimeout(() => style_general_abstract_headers(frm), 600);
  },

  before_save: function (frm) {
    // Existing order — keep this exact sequence
    generate_iow_abs_data(frm);
    update_sales_invoice_items(frm);
    calculate_total_net_amount(frm);
    calculate_groups(frm);
    calculate_invoice_table(frm);

    // ✅ UPDATE DISCOUNT & GRAND TOTAL BEFORE SAVE
    update_discount_and_grand_total(frm);
  },

  validate: function (frm) {
    update_sales_invoice_items(frm);
    calculate_total_net_amount(frm);

    // ✅ ENSURE DISCOUNT IS SET DURING VALIDATION
    update_discount_and_grand_total(frm);
  },

  // Trigger on measurement changes
  custom_purchase_invoice_measurement_entry_add: function (frm, cdt, cdn) {
    update_total_qty_and_iow(frm, cdt, cdn, true);
    calculate_invoice_table(frm); // ← ADD
    highlight_edited_measurement_rows(frm); // ← Add this
    setTimeout(() => update_sales_invoice_items(frm), 500);
    setTimeout(() => reorder_measurement_table_with_cos_at_bottom(frm), 800);
  },
  custom_purchase_invoice_measurement_entry_remove: function (frm) {
    calculate_total_net_amount(frm);
    setTimeout(() => {
      generate_iow_abs_data(frm);
      update_sales_invoice_items(frm);
    }, 500);
  },
  custom_iow_abs_add: function (frm) {
    calculate_total_net_amount(frm);
  },
  custom_iow_abs_remove: function (frm) {
    calculate_total_net_amount(frm);
  },
  custom_iow_abs_on_form_rendered: function (frm) {
    calculate_total_net_amount(frm);
  },

  // Also trigger on field changes inside measurement rows
  nos: function (frm, cdt, cdn) {
    update_total_qty_and_iow(frm, cdt, cdn, true);
    setTimeout(() => update_sales_invoice_items(frm), 600);
  },
  length: function (frm, cdt, cdn) {
    update_total_qty_and_iow(frm, cdt, cdn, true);
    setTimeout(() => update_sales_invoice_items(frm), 600);
  },
  breath: function (frm, cdt, cdn) {
    update_total_qty_and_iow(frm, cdt, cdn, true);
    setTimeout(() => update_sales_invoice_items(frm), 600);
  },
  depth: function (frm, cdt, cdn) {
    update_total_qty_and_iow(frm, cdt, cdn, true);
    setTimeout(() => update_sales_invoice_items(frm), 600);
  },

  // NEW: Helper function to update discount based on invoice table
  update_discount_from_invoice_table: function (frm) {
    const invoice_table = frm.doc.custom_invoice || [];

    // Get "TOTAL Value of Work Executed (Including GST)" - index 5
    const total_with_gst_row = invoice_table[5];
    const total_with_gst = flt(total_with_gst_row?.amount || 0);

    // Get "Net Payable Amount" - index 11
    const net_payable_row = invoice_table[11];
    const net_payable = flt(net_payable_row?.amount || 0);

    // Calculate discount (difference)
    const discount_amt = total_with_gst - net_payable;

    // Only set discount if there's a positive difference
    if (discount_amt > 0 && total_with_gst > 0) {
      frm.set_value("apply_discount_on", "Grand Total");
      frm.set_value("discount_amount", discount_amt);

      // Also update grand_total to match net_payable
      // frm.set_value("grand_total", net_payable);
      // frm.set_value("base_grand_total", net_payable);
      // frm.set_value("rounded_total", Math.round(net_payable));
      // frm.set_value("base_rounded_total", Math.round(net_payable));
      // frm.set_value("outstanding_amount", net_payable);

      console.log(`✅ Discount updated: ${format_currency(discount_amt)} (${format_currency(total_with_gst)} - ${format_currency(net_payable)})`);
    }
  },

  after_save: function (frm) {
    // PREVENT INFINITE LOOP - Check if this is a GST sync save
    if (frm._gst_sync_in_progress) {
      frm._gst_sync_in_progress = false;

      // ✅ NOW trigger payment totals refresh AFTER GST sync completes
      setTimeout(() => {
        refresh_payment_abs_with_totals(frm);
        update_discount_and_grand_total(frm); // ← ADD THIS LINE
        // auto_calculate_gst_percentages(frm); // ← Add this line

      }, 500);
      return;
    }

    if (!frm.doc.items || frm.doc.items.length === 0) return;
    setTimeout(() => {
      frappe.model.with_doc("Sales Invoice", frm.doc.name, () => {
        const doc = frappe.get_doc("Sales Invoice", frm.doc.name);
        const items = doc.items || [];
        let total_sgst = 0, total_cgst = 0, total_igst = 0;
        let total_cess = 0, total_cess_non = 0;
        // For weighted average rate
        let sgst_weighted = 0, cgst_weighted = 0, igst_weighted = 0;
        let sgst_base = 0, cgst_base = 0, igst_base = 0;
        items.forEach(item => {
          const taxable = flt(item.base_net_amount || item.amount || 0);
          const sgst_amt = flt(item.cgst_amount || 0); // intra-state: cgst = sgst
          const cgst_amt = flt(item.cgst_amount || 0);
          const igst_amt = flt(item.igst_amount || 0);
          const sgst_rate = flt(item.sgst_rate || item.cgst_rate || 0);
          const cgst_rate = flt(item.cgst_rate || item.sgst_rate || 0);
          const igst_rate = flt(item.igst_rate || 0);
          total_sgst += sgst_amt;
          total_cgst += cgst_amt;
          total_igst += igst_amt;
          total_cess += flt(item.cess_amount || 0);
          total_cess_non += flt(item.cess_non_advol_amount || 0);
          // Weighted average: (rate × taxable_amount)
          if (sgst_rate > 0 && taxable > 0) {
            sgst_weighted += sgst_rate * taxable;
            sgst_base += taxable;
          }
          if (cgst_rate > 0 && taxable > 0) {
            cgst_weighted += cgst_rate * taxable;
            cgst_base += taxable;
          }
          if (igst_rate > 0 && taxable > 0) {
            igst_weighted += igst_rate * taxable;
            igst_base += taxable;
          }
        });
        // Final weighted average rates
        const final_sgst_rate = sgst_base > 0 ? sgst_weighted / sgst_base : 0;
        const final_cgst_rate = cgst_base > 0 ? cgst_weighted / cgst_base : 0;
        const final_igst_rate = igst_base > 0 ? igst_weighted / igst_base : 0;
        const abs = frm.doc.custom_purchase_invoice_general_abstract || [];

        // Check if GST values need updating
        const d1_row = abs.find(r => r.sino === "D1");
        const d2_row = abs.find(r => r.sino === "D2");
        const d3_row = abs.find(r => r.sino === "D3");

        const needs_update = (
          Math.abs(flt(d1_row?.current_bill || 0) - total_sgst) > 0.01 ||
          Math.abs(flt(d2_row?.current_bill || 0) - total_cgst) > 0.01 ||
          Math.abs(flt(d3_row?.current_bill || 0) - total_igst) > 0.01
        );

        // Only save if values actually changed
        if (!needs_update) {
          console.log("GST values already synced, skipping save");
          // Still refresh payment totals even if no GST update needed
          setTimeout(() => {
            refresh_payment_abs_with_totals(frm);
            update_discount_and_grand_total(frm); // ← ADD THIS LINE
          }, 500); return;
        }

        const update_tax_row = (sino, amount, rate) => {
          const row = abs.find(r => r.sino === sino);
          if (row) {
            frappe.model.set_value(row.doctype, row.name, "current_bill", amount);
            frappe.model.set_value(row.doctype, row.name, "previous_bill", 0);
            frappe.model.set_value(row.doctype, row.name, "total_value_upto_this_bill", amount);
            frappe.model.set_value(row.doctype, row.name, "per", flt(rate).toFixed(4));
          }
        };
        // Update with 100% accurate values
        update_tax_row("D1", total_sgst, final_sgst_rate); // SGST
        update_tax_row("D2", total_cgst, final_cgst_rate); // CGST
        update_tax_row("D3", total_igst, final_igst_rate); // IGST
        update_tax_row("F4", total_cess, 0); // Cess
        update_tax_row("F5", total_cess_non, 0); // Other Taxes - LWF as proxy for Cess Non-Advol?
        frm.refresh_field("custom_purchase_invoice_general_abstract");
        // Recalculate everything
        calculate_groups(frm);
        calculate_total_net_amount(frm);
        calculate_invoice_table(frm);

        // ========================================
        // NEW: UPDATE GRAND TOTAL FROM INVOICE TABLE
        // =======================================

        frm._gst_sync_in_progress = true;


        frm.save().then(() => {
          // Success message with exact rates
          frappe.show_alert({
            message: `
            <b>Tax Sync Complete (100% Accurate)</b><br><br>
            SGST: ${format_currency(total_sgst)} @ <b>${final_sgst_rate.toFixed(4)}%</b><br>
            CGST: ${format_currency(total_cgst)} @ <b>${final_cgst_rate.toFixed(4)}%</b><br>
            IGST: ${format_currency(total_igst)} @ <b>${final_igst_rate.toFixed(4)}%</b>
          `,
            indicator: "green"
          }, 10);
        }).catch(() => {
          // Reset flag if save fails
          frm._gst_sync_in_progress = false;
        });


        // // Success message with exact rates
        // frappe.show_alert({
        //   message: `
        //   <b>Tax Sync Complete (100% Accurate)</b><br><br>
        //   SGST: ${format_currency(total_sgst)} @ <b>${final_sgst_rate.toFixed(4)}%</b><br>
        //   CGST: ${format_currency(total_cgst)} @ <b>${final_cgst_rate.toFixed(4)}%</b><br>
        //   IGST: ${format_currency(total_igst)} @ <b>${final_igst_rate.toFixed(4)}%</b>
        // `,
        //   indicator: "green"
        // }, 10);


      });
    }, 1500);

    setTimeout(() => style_general_abstract_headers(frm), 800);

    // Load payments for this invoice after save (if payments exist)
    // setTimeout(() => {
    //   load_own_invoice_payments(frm);
    // }, 2000);
  }



  // validate: function (frm) {
  //   update_sales_invoice_items(frm);
  // },
});

["nos", "length", "breath", "depth", "previous_bill_qty"].forEach(function (
  field
) {
  frappe.ui.form.on(
    "Purchase Invoice Measurement Entry",
    field,
    function (frm, cdt, cdn) {
      update_total_qty_and_iow(frm, cdt, cdn, true);
      highlight_edited_measurement_rows(frm); // ← Add this
      setTimeout(() => update_sales_invoice_items(frm), 300);  // Real-time

      const row = locals[cdt][cdn];
      if (!row.boq_no) return;

      const boq = (frm.doc.custom_boq_detail || []).find(
        (x) => x.boq_no === row.boq_no
      );
      if (!boq) return;

      const boq_qty = boq.total_quantity ? flt(boq.total_quantity) : flt(boq.quantityi);
      const cumulative = flt(row.total_qty) + flt(row.previous_bill_qty || 0);

      if (cumulative > boq_qty) {
        // Simple message exactly as you asked
        frappe.msgprint({
          title: "Qty limit exceeds",
          message: `BOQ No: <b>${row.boq_no}</b><br>
                         Allowed: <b>${boq_qty}</b><br>
                         Trying to bill: <b>${cumulative}</b>`,
          indicator: "red",
        });

        frappe.show_alert("Qty limit exceeds for " + row.boq_no, 4);
      }
    }
  );
});

frappe.ui.form.on("Purchase Invoice Payment Abstract", {
  current_bill: function (frm, cdt, cdn) {
    const child = locals[cdt][cdn];
    const prev = flt(child.previous_bill || 0);
    const cur = flt(child.current_bill || 0);
    frappe.model.set_value(cdt, cdn, "total_value_upto_this_bill", prev + cur);
    calculate_groups(frm);
    setTimeout(() => {
      calculate_invoice_table(frm);
      update_discount_and_grand_total(frm); // ✅ ADD THIS LINE
    }, 500);
  },
  previous_bill: function (frm, cdt, cdn) {
    const child = locals[cdt][cdn];
    const prev = flt(child.previous_bill || 0);
    const cur = flt(child.current_bill || 0);
    frappe.model.set_value(cdt, cdn, "total_value_upto_this_bill", prev + cur);
    calculate_groups(frm);
    setTimeout(() => {
      calculate_invoice_table(frm);
      update_discount_and_grand_total(frm); // ✅ ADD THIS LINE
    }, 500);
  },
  per: function (frm, cdt, cdn) {
    const child = locals[cdt][cdn];
    const sino = child.sino;
    // === SPECIAL HANDLING FOR SL.NO I (Payment Recommended %) ===
    if (sino === 'I') {
      const pct = flt(child.per || 0);
      frappe.model.set_value(cdt, cdn, "description",
        `Payment recommended for release from Basic value & ${pct.toFixed(2)}% (A)`
      );
      // Trigger full recalculation when user changes the % in SL.NO I
      calculate_total_net_amount(frm);
      calculate_groups(frm);
      setTimeout(() => calculate_invoice_table(frm), 500);
      return; // Skip default per logic for this row
    }

    // === SPECIAL HANDLING FOR SL.NO K1 (Payment Hold %) ===
    if (sino === 'K1') {
      const rows = frm.doc.custom_purchase_invoice_general_abstract;
      const rowA = rows.find(r => r.sino === 'A');
      const basic_this_bill = flt(rowA ? rowA.current_bill : 0);

      if (basic_this_bill > 0) {
        const hold_pct = flt(child.per || 0) / 100;
        const current_hold = -(basic_this_bill * hold_pct);
        const previous_hold = flt(child.previous_bill || 0);

        frappe.model.set_value(cdt, cdn, "current_bill", current_hold);
        frappe.model.set_value(cdt, cdn, "total_value_upto_this_bill", current_hold + previous_hold);
        frappe.model.set_value(cdt, cdn, "remarks", `${flt(child.per).toFixed(2)}% Hold`);
      }

      // Recalculate everything
      calculate_groups(frm);
      calculate_total_net_amount(frm);
      setTimeout(() => {
        calculate_invoice_table(frm);
        update_discount_and_grand_total(frm); // ✅ ADD THIS LINE
      }, 500); return; // Exit early to skip default per logic
    }

    const pct = flt(child.per) / 100;
    const rows = frm.doc.custom_purchase_invoice_general_abstract;
    const rowC = rows.find(r => r.sino === 'C');
    const cCur = flt(rowC ? rowC.current_bill : 0);
    let curVal = 0;
    // SGST, CGST, IGST (D1, D2, D3)
    if (['D1', 'D2', 'D3'].includes(sino)) {
      curVal = (cCur * pct);
    }
    // TDS, Professional, Cess, LWF (F1..F5)
    if (['F1', 'F2', 'F3', 'F4', 'F5'].includes(sino)) {
      curVal = -((cCur * pct));
    }
    // TCS, LWF (G1, G2)
    if (['G1', 'G2'].includes(sino)) {
      curVal = (cCur * pct);
    }
    // Mobilization Recovery - Basic (K2)
    if (sino === 'K2') {
      curVal = -((cCur * pct));
    }
    // Mobilization Recovery - Tax (K3)
    if (sino === 'K3') {
      const taxRow = rows.find(r => r.sino === 'D');
      const taxCur = flt(taxRow ? taxRow.current_bill : 0);
      curVal = -((taxCur * pct));
    }
    // Retention (K4)
    if (sino === 'K4') {
      curVal = -((cCur * pct));
    }
    frappe.model.set_value(cdt, cdn, "current_bill", curVal);
    frappe.model.set_value(cdt, cdn, "total_value_upto_this_bill", curVal + flt(child.previous_bill));
    calculate_groups(frm);
    setTimeout(() => {
      calculate_invoice_table(frm);
      update_discount_and_grand_total(frm); // ✅ ADD THIS LINE
    }, 500);
  },

});

function calculate_groups(frm) {
  const rows = frm.doc.custom_purchase_invoice_general_abstract || [];
  if (!rows.length) return;

  const getRowBySlNo = (slNo) => rows.find(r => r.sino === slNo);
  const sumCurrentBySlNos = (slNos) => slNos.reduce((sum, sl) => sum + flt(getRowBySlNo(sl)?.current_bill || 0), 0);
  const sumPreviousBySlNos = (slNos) => slNos.reduce((sum, sl) => sum + flt(getRowBySlNo(sl)?.previous_bill || 0), 0);

  // Pre-calculate all group sums locally
  const group_sums = {
    'C': { cur: sumCurrentBySlNos(['A', 'A1', 'B', 'B1']), prev: sumPreviousBySlNos(['A', 'A1', 'B', 'B1']) },
    'D': { cur: sumCurrentBySlNos(['D1', 'D2', 'D3']), prev: sumPreviousBySlNos(['D1', 'D2', 'D3']) },
    'E': { cur: sumCurrentBySlNos(['C', 'D']), prev: sumPreviousBySlNos(['C', 'D']) },
    'F': { cur: sumCurrentBySlNos(['F1', 'F2', 'F3', 'F4', 'F5']), prev: sumPreviousBySlNos(['F1', 'F2', 'F3', 'F4', 'F5']) },
    'G': { cur: sumCurrentBySlNos(['G1', 'G2']), prev: sumPreviousBySlNos(['G1', 'G2']) },
    'H': { cur: sumCurrentBySlNos(['E', 'F', 'G']), prev: sumPreviousBySlNos(['E', 'F', 'G']) },
    'K': { cur: sumCurrentBySlNos(['K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8', 'K9', 'K10', 'K11', 'K12', 'K13', 'K14', 'K15']), prev: sumPreviousBySlNos(['K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8', 'K9', 'K10', 'K11', 'K12', 'K13', 'K14', 'K15']) },
    'L': { cur: sumCurrentBySlNos(['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11', 'L12', 'L13']), prev: sumPreviousBySlNos(['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11', 'L12', 'L13']) },
  };

  // Compute derived groups
  group_sums['M'] = { cur: flt(group_sums['H'].cur) + flt(group_sums['K'].cur) + flt(group_sums['L'].cur), prev: flt(group_sums['H'].prev) + flt(group_sums['K'].prev) + flt(group_sums['L'].prev) };
  group_sums['N'] = { cur: group_sums['M'].cur, prev: group_sums['M'].prev };

  let needs_refresh = false;

  // Apply only if values changed
  Object.keys(group_sums).forEach(slNo => {
    const tgt = getRowBySlNo(slNo);
    if (tgt) {
      const new_cur = group_sums[slNo].cur;
      const new_prev = group_sums[slNo].prev;
      const new_total = new_cur + new_prev;

      if (flt(tgt.current_bill) !== new_cur || flt(tgt.previous_bill) !== new_prev || flt(tgt.total_value_upto_this_bill) !== new_total) {
        tgt.current_bill = new_cur;
        tgt.previous_bill = new_prev;
        tgt.total_value_upto_this_bill = new_total;
        needs_refresh = true;
      }
    }
  });

  if (needs_refresh) {
    frm.refresh_field("custom_purchase_invoice_general_abstract");
  }
}

function restore_gst_percentages_on_load(frm) {
  const rows = frm.doc.custom_purchase_invoice_general_abstract || [];
  if (!rows.length) return;

  const getRow = (sl) => rows.find(r => r.sino === sl);
  const rowC = getRow('C');
  const base_value = flt(rowC?.current_bill || 0);

  if (base_value <= 0) return;

  let updated = false;

  ['D1', 'D2', 'D3'].forEach(sino => {
    const row = getRow(sino);
    if (!row) return;

    const gst_amount = flt(row.current_bill || 0);
    const current_pct = flt(row.per || 0);

    // Strategy 1: Calculate from amount if percentage is 0
    if (gst_amount > 0 && current_pct === 0) {
      row.per = (gst_amount / base_value) * 100;
      updated = true;
    }
    // Strategy 2: Get from items table if both are 0
    else if (gst_amount === 0 && current_pct === 0) {
      const items = frm.doc.items || [];

      if (items.length > 0) {
        let rate_from_items = 0;

        if (sino === 'D1') rate_from_items = flt(items[0].sgst_rate || 0);
        else if (sino === 'D2') rate_from_items = flt(items[0].cgst_rate || 0);
        else if (sino === 'D3') rate_from_items = flt(items[0].igst_rate || 0);

        if (rate_from_items > 0) {
          row.per = rate_from_items;
          updated = true;
        }
      }
    }
  });

  if (updated) {
    frm.refresh_field("custom_purchase_invoice_general_abstract");
  }
}

/* ==============================================================
   MAIN CALCULATION
   ============================================================== */
function calculate_total_net_amount(frm) {
  const iow = frm.doc.custom_iow_abs || [];
  const abs = frm.doc.custom_purchase_invoice_general_abstract || [];
  const payment_abs = frm.doc.custom_payment_abs || [];
  let currentBasic = 0, currentCos = 0, previousBasic = 0, previousCos = 0;
  iow.forEach((r) => {
    if (r.type !== "COS") { // BOQ items
      currentBasic += flt(r.current_amt);
      previousBasic += flt(r.previous_amt);
    }
    else {
      currentCos += flt(r.current_amt);
      previousCos += flt(r.previous_amt);
    }
  });
  let running_bill_total = 0;
  payment_abs.forEach((row) => {
    if (row.type === "Running Bill") {
      running_bill_total += flt(row.payment_received);
    }
  });
  const getRowBySlNo = (slNo) => abs.find(r => r.sino === slNo);
  const updateRow = (targetSlNo, cur, prev) => {
    const tgt = getRowBySlNo(targetSlNo);
    if (tgt) {
      frappe.model.set_value(tgt.doctype, tgt.name, "current_bill", cur);
      frappe.model.set_value(tgt.doctype, tgt.name, "previous_bill", prev);
      frappe.model.set_value(
        tgt.doctype,
        tgt.name,
        "total_value_upto_this_bill",
        cur + prev
      );
    }
  };
  // Set L2
  // updateRow('L2', running_bill_total, 0);
  updateRow('L2', 0, running_bill_total);

  // Set A
  updateRow('A', currentBasic, previousBasic);
  // Set A1
  updateRow('A1', currentCos, previousCos);

  frm.doc.custom_purchase_invoice_general_abstract
    .filter(r => !r.sino || r.sino === "")
    .forEach(r => {
      frappe.model.set_value(r.doctype, r.name, "current_bill", 0);
      frappe.model.set_value(r.doctype, r.name, "previous_bill", 0);
      frappe.model.set_value(r.doctype, r.name, "total_value_upto_this_bill", 0);
      frappe.model.set_value(r.doctype, r.name, "per", null);
    });

  // Set J remarks
  const rowJ = getRowBySlNo('J');
  if (rowJ && payment_abs.length > 0) {
    const mob_advance = payment_abs.find(p => p.type === "Mobilization Advance") || payment_abs[0];
    if (mob_advance) {
      const mob_amt = flt(mob_advance.payment_received || 0);
      updateRow('J', 0, 0);
      frappe.model.set_value(rowJ.doctype, rowJ.name, "remarks", `Mob.Adv: ${format_currency(mob_amt)}`);
      frappe.model.set_value(rowJ.doctype, rowJ.name, "per", 0);
    }
  }
  // Set I
  const rowI = getRowBySlNo('I');
  const basic_this_bill = flt(getRowBySlNo('A')?.current_bill || 0);
  if (rowI && basic_this_bill > 0) {
    const pct = flt(rowI.per || 0) / 100;
    const current_amt = basic_this_bill * pct;
    const previous_amt = flt(rowI.previous_bill || 0);
    updateRow('I', current_amt, previous_amt);
    frappe.model.set_value(rowI.doctype, rowI.name, "description",
      `Payment recommended for release from Basic value & ${pct.toFixed(2)}% (A)`);
  }

  calculate_all_percentages(frm);
  calculate_groups(frm);

  // auto_calculate_gst_percentages(frm); // ← ADD THIS LINE



  // Set K1
  const rowK1 = getRowBySlNo('K1');
  if (rowK1 && basic_this_bill > 0) {
    const recommended_pct = flt(rowI.per || 0) / 100;
    const hold_pct = 100 - (recommended_pct * 100);
    const current_hold = -(basic_this_bill * (hold_pct / 100));
    const previous_hold = flt(rowK1.previous_bill || 0);
    updateRow('K1', current_hold, previous_hold);
    frappe.model.set_value(rowK1.doctype, rowK1.name, "per", hold_pct.toFixed(2));
    frappe.model.set_value(rowK1.doctype, rowK1.name, "remarks", `${hold_pct.toFixed(2)}% Hold`);
  }

  frm.refresh_field("custom_purchase_invoice_general_abstract");
  calculate_invoice_table(frm);
}


function calculate_all_percentages(frm) {
  const rows = frm.doc.custom_purchase_invoice_general_abstract || [];
  if (!rows.length) return;

  const getRow = (sl) => rows.find(r => r.sino === sl);
  const cCur = flt(getRow('C')?.current_bill || 0);
  const taxCur = flt(getRow('D')?.current_bill || 0);

  let needs_refresh = false;

  const apply_pct = (sl, base, multiplier = 1) => {
    const row = getRow(sl);
    if (!row) return;
    const pct = flt(row.per || 0) / 100;
    if (pct === 0) return;

    const new_cur = multiplier * base * pct;
    const prev = flt(row.previous_bill || 0);
    const new_total = new_cur + prev;

    if (flt(row.current_bill) !== new_cur || flt(row.total_value_upto_this_bill) !== new_total) {
      row.current_bill = new_cur;
      row.total_value_upto_this_bill = new_total;
      needs_refresh = true;
    }
  };

  // ✅ SPECIAL HANDLING FOR GST (D1, D2, D3) - Auto-calculate percentage if not set
  ['D1', 'D2', 'D3'].forEach(sl => {
    const row = getRow(sl);
    if (!row) return;

    const pct = flt(row.per || 0) / 100;
    const amount = flt(row.current_bill || 0);

    // If percentage is 0 but amount exists, calculate percentage
    if (pct === 0 && amount > 0 && cCur > 0) {
      const calculated_pct = (amount / cCur) * 100;
      row.per = calculated_pct;
      needs_refresh = true;
    }
    // If percentage exists, apply it
    else if (pct > 0) {
      apply_pct(sl, cCur, 1);
    }
  });


  // Apply percentages
  // ['D1', 'D2', 'D3', 'G1', 'G2'].forEach(sl => apply_pct(sl, cCur, 1));
  ['G1', 'G2'].forEach(sl => apply_pct(sl, cCur, 1));
  ['F1', 'F2', 'F3', 'F4', 'F5', 'K2', 'K4'].forEach(sl => apply_pct(sl, cCur, -1));

  // K3: Mobilization Recovery Tax
  const k3_row = getRow('K3');
  if (k3_row) {
    const pct = flt(k3_row.per || 0) / 100;
    if (pct > 0) {
      const new_cur = -(taxCur * pct);
      const prev = flt(k3_row.previous_bill || 0);
      const new_total = new_cur + prev;
      if (flt(k3_row.current_bill) !== new_cur || flt(k3_row.total_value_upto_this_bill) !== new_total) {
        k3_row.current_bill = new_cur;
        k3_row.total_value_upto_this_bill = new_total;
        needs_refresh = true;
      }
    }
  }

  if (needs_refresh) {
    frm.refresh_field("custom_purchase_invoice_general_abstract");
    calculate_groups(frm); // Only call once at end
  }
}

function populate_general_abstract_from_template(frm) {
  frm.clear_table("custom_purchase_invoice_general_abstract");

  // Fetch the latest submitted General Abs Dynamic document
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "General Abs Dynamic",
      filters: { docstatus: 1 },
      fields: ["name"],
      order_by: "modified desc",
      limit_page_length: 1
    },
    callback: function (r) {
      if (!r.message || r.message.length === 0) {
        frappe.msgprint("No submitted General Abs Dynamic template found. Please create and submit one.");
        return;
      }

      const template_name = r.message[0].name;

      frappe.model.with_doc("General Abs Dynamic", template_name, function () {
        const template = frappe.get_doc("General Abs Dynamic", template_name);

        if (!template.general_abs_items || template.general_abs_items.length === 0) {
          frappe.msgprint("General Abs Dynamic template has no items configured.");
          return;
        }

        // Sort by idx for correct order
        const sorted_lines = template.general_abs_items.slice().sort((a, b) => flt(a.idx) - flt(b.idx));

        sorted_lines.forEach(line => {
          const row = frm.add_child("custom_purchase_invoice_general_abstract");
          row.sino = line.sino || "";
          row.description = line.description || "";
          row.per = line.is_header ? null : (line.default_percentage || 0);
          row.current_bill = line.is_header || line.is_total_row ? null : 0;
          row.previous_bill = line.is_header || line.is_total_row ? null : 0;
          row.total_value_upto_this_bill = line.is_header || line.is_total_row ? null : 0;
        });

        frm.refresh_field("custom_purchase_invoice_general_abstract");

        setTimeout(() => {
          style_general_abstract_headers(frm);
          calculate_groups(frm);
          calculate_total_net_amount(frm);
          calculate_invoice_table(frm);
          update_discount_and_grand_total(frm);
          refresh_payment_abs_with_totals(frm);
        }, 600);
      });
    }
  });
}

// ==============================================================
// FIX FOR SINO N - SHOW ONLY "TOTAL VALUE UPTO THIS BILL"
// Hide: per, current_bill, previous_bill columns
// ==============================================================

function style_general_abstract_headers(frm) {
  const field = frm.get_field("custom_purchase_invoice_general_abstract");
  if (!field || !field.grid) return;

  const grid = field.grid;

  const apply_styles = () => {
    if (!grid.grid_rows || grid.grid_rows.length === 0) return;

    grid.grid_rows.forEach(row_obj => {
      if (!row_obj || !row_obj.doc) return;
      const row = row_obj.doc;

      // Reset styles
      row_obj.row.css({
        "background-color": "",
        "font-weight": "",
        "font-size": "",
        "color": "",
        "border-bottom": "",
        "text-align": "",
        "border-top": ""
      });

      // === SPECIAL HANDLING FOR SINO N - SHOW ONLY TOTAL ===
      if (row.sino === "N") {
        row_obj.row.css({
          "background-color": "#d4edda",
          "font-weight": "bold",
          "font-size": "15px",
          "color": "#155724",
          "border-top": "3px double #28a745",
          "border-bottom": "3px double #28a745"
        });

        // Hide per, current_bill, and previous_bill columns for sino N
        row_obj.toggle_display("per", false);
        row_obj.toggle_display("current_bill", false);
        row_obj.toggle_display("previous_bill", false);

        // Clear the cells to ensure nothing shows
        const per_cell = row_obj.row.find(`.grid-static-col[data-fieldname="per"]`);
        const current_cell = row_obj.row.find(`.grid-static-col[data-fieldname="current_bill"]`);
        const prev_cell = row_obj.row.find(`.grid-static-col[data-fieldname="previous_bill"]`);

        if (per_cell.length) per_cell.empty();
        if (current_cell.length) current_cell.empty();
        if (prev_cell.length) prev_cell.empty();

        // Make total_value_upto_this_bill more prominent
        const total_cell = row_obj.row.find(`.grid-static-col[data-fieldname="total_value_upto_this_bill"]`);
        if (total_cell.length) {
          total_cell.css({
            "font-size": "16px",
            "font-weight": "bold",
            "color": "#155724"
          });
        }

        return; // Skip other styling for sino N
      }

      // Regular header rows (empty sino)
      if (row.sino === "" || row.sino === null) {
        row_obj.row.css({
          "background-color": "#e9ecef",
          "font-weight": "bold",
          "font-size": "14.5px",
          "color": "#212529",
          "border-bottom": "2px solid #adb5bd",
          "text-align": "center"
        });

        // Hide the 4 value columns for headers
        ["per", "current_bill", "previous_bill", "total_value_upto_this_bill"].forEach(f => {
          row_obj.toggle_display(f, false);
          const cell = row_obj.row.find(`.grid-static-col[data-fieldname="${f}"]`);
          if (cell.length) cell.empty();
        });
      } else {
        // Data rows - total rows styling (excluding N, which is handled above)
        const isTotalRow = ['C', 'D', 'E', 'F', 'G', 'H', 'K', 'L', 'M'].includes(row.sino);
        if (isTotalRow) {
          row_obj.row.css({
            "font-weight": "bold",
            "background-color": "#f8f9fa"
          });
        }

        // Make total rows read-only
        row_obj.toggle_editable("current_bill", !isTotalRow);
        row_obj.toggle_editable("previous_bill", !isTotalRow);
        row_obj.toggle_editable("total_value_upto_this_bill", !isTotalRow);
      }
    });
  };

  // Initial apply
  apply_styles();

  // Override grid refresh to maintain styles
  const original_refresh = grid.refresh;
  grid.refresh = function () {
    const result = original_refresh.apply(this, arguments);
    setTimeout(apply_styles, 100);
    return result;
  };

  // Apply on row render (handles pagination, sorting, etc.)
  $(grid.wrapper).off("grid-row-render.general_abstract").on("grid-row-render.general_abstract", function (e, grid_row) {
    setTimeout(() => {
      const row = grid_row.doc;
      if (!row) return;

      grid_row.row.css({
        "background-color": "",
        "font-weight": "",
        "font-size": "",
        "color": "",
        "border-bottom": "",
        "text-align": ""
      });

      // === SINO N SPECIAL HANDLING ===
      if (row.sino === "N") {
        grid_row.row.css({
          "background-color": "#d4edda",
          "font-weight": "bold",
          "font-size": "15px",
          "color": "#155724",
          "border-top": "3px double #28a745",
          "border-bottom": "3px double #28a745"
        });

        // Hide columns
        grid_row.toggle_display("per", false);
        grid_row.toggle_display("current_bill", false);
        grid_row.toggle_display("previous_bill", false);

        // Clear cells
        const per_cell = grid_row.row.find(`.grid-static-col[data-fieldname="per"]`);
        const current_cell = grid_row.row.find(`.grid-static-col[data-fieldname="current_bill"]`);
        const prev_cell = grid_row.row.find(`.grid-static-col[data-fieldname="previous_bill"]`);

        if (per_cell.length) per_cell.empty();
        if (current_cell.length) current_cell.empty();
        if (prev_cell.length) prev_cell.empty();

        // Highlight total column
        const total_cell = grid_row.row.find(`.grid-static-col[data-fieldname="total_value_upto_this_bill"]`);
        if (total_cell.length) {
          total_cell.css({
            "font-size": "16px",
            "font-weight": "bold",
            "color": "#155724"
          });
        }

        return;
      }

      // Regular headers
      if (row.sino === "" || row.sino === null) {
        grid_row.row.css({
          "background-color": "#e9ecef",
          "font-weight": "bold",
          "font-size": "14.5px",
          "color": "#212529",
          "border-bottom": "2px solid #adb5bd",
          "text-align": "center"
        });

        ["per", "current_bill", "previous_bill", "total_value_upto_this_bill"].forEach(f => {
          grid_row.toggle_display(f, false);
          const cell = grid_row.row.find(`.grid-static-col[data-fieldname="${f}"]`);
          if (cell.length) cell.empty();
        });
      } else {
        const isTotalRow = ['C', 'D', 'E', 'F', 'G', 'H', 'K', 'L', 'M'].includes(row.sino);
        if (isTotalRow) {
          grid_row.row.css({
            "font-weight": "bold",
            "background-color": "#f8f9fa"
          });
        }

        grid_row.toggle_editable("current_bill", !isTotalRow);
        grid_row.toggle_editable("previous_bill", !isTotalRow);
        grid_row.toggle_editable("total_value_upto_this_bill", !isTotalRow);
      }
    }, 50);
  });

  // Handle pagination clicks
  $(grid.wrapper).off("click.pagination_style").on("click.pagination_style", ".grid-pagination .page-link, .grid-footer .btn", () => {
    setTimeout(apply_styles, 200);
  });

  // MutationObserver for dynamic DOM changes
  if (!window.generalAbstractObserver) {
    const observer = new MutationObserver(() => {
      setTimeout(apply_styles, 150);
    });
    const gridBody = grid.wrapper.find('.grid-body')[0];
    if (gridBody) {
      observer.observe(gridBody, { childList: true, subtree: true });
      window.generalAbstractObserver = observer;
    }
  }

  console.log("✅ Sino N styling applied - showing only Total Value column");
}


function make_abstract_readonly(frm) {
  setTimeout(() => {
    const grid = frm.fields_dict["custom_purchase_invoice_general_abstract"]?.grid;
    if (!grid) return;

    grid.grid_rows.forEach(row_obj => {
      const row = row_obj.doc;
      if (!row) return;

      const isHeader = row.sino === "";

      if (isHeader) {
        // COMPLETELY HIDE the 4 value columns for header rows
        row_obj.toggle_display("per", false);
        row_obj.toggle_display("current_bill", false);
        row_obj.toggle_display("previous_bill", false);
        row_obj.toggle_display("total_value_upto_this_bill", false);

        // Styling
        row_obj.row.css({
          "background-color": "#b1b1b1ff",
          "font-weight": "bold",
          "font-size": "14px",
          "color": "#2c3e50"
        });
      } else {
        const isTotal = ['C', 'D', 'E', 'F', 'G', 'H', 'K', 'L', 'M', 'N'].includes(row.sino);
        row_obj.toggle_editable("current_bill", !isTotal);
        row_obj.toggle_editable("previous_bill", !isTotal);
        row_obj.toggle_editable("total_value_upto_this_bill", !isTotal);
      }
    });
  }, 500);
}

function highlight_iow_abs_rows(frm) {
  const grid = frm.fields_dict["custom_iow_abs"]?.grid;
  if (!grid) return;

  const apply_highlight = () => {
    if (!grid.grid_rows || grid.grid_rows.length === 0) return;

    grid.grid_rows.forEach(row_obj => {
      const row = row_obj.doc;
      if (!row) return;

      // Reset all styles first
      row_obj.row?.css({
        "background-color": "",
        "border-left": "",
        "font-weight": "",
        "box-shadow": ""
      });
      row_obj.row?.find('.cos-badge, .edited-badge, .billed-badge').remove();

      const current_qty = flt(row.current_qty);
      const is_cos = row.is_cos_item === 1;
      const has_edited = row.has_edited_measurements === 1;
      const desc_cell = row_obj.columns.description?.$wrapper;

      // Priority 1: COS items with current_qty > 0 (Orange)
      // if (is_cos && current_qty > 0) {
      //   row_obj.row.css({
      //     "background-color": "#fff8e1",
      //     "border-left": "5px solid #ff9800",
      //     "font-weight": "600",
      //     "box-shadow": "0 2px 4px rgba(255,152,0,0.3)"
      //   });

      //   if (desc_cell && !desc_cell.find('.cos-badge').length) {
      //     $('<span class="badge badge-warning cos-badge" style="margin-left:8px; font-size:9px; background:#ff9800; color:white;">COS</span>')
      //       .appendTo(desc_cell);
      //   }
      // }
      // Priority 2: Edited/Billed items with current_qty > 0 (Dark Green)
      if (current_qty > 0 && has_edited) {
        row_obj.row.css({
          "background-color": "#d4edda",
          "border-left": "4px solid #28a745",
          "font-weight": "600",
          "box-shadow": "0 2px 4px rgba(40,167,69,0.3)"
        });

        if (desc_cell && !desc_cell.find('.billed-badge').length) {
          $('<span class="badge badge-success billed-badge" style="margin-left:8px; font-size:9px; background:#28a745; color:white;">BILLED</span>')
            .appendTo(desc_cell);
        }
      }
      // Priority 3: Regular billed items (current_qty > 0 but not edited) - Light green
      else if (current_qty > 0) {
        row_obj.row.css({
          "background-color": "#e8f5e9",
          "border-left": "3px solid #66bb6a",
          "font-weight": "500"
        });
      }
    });
  };

  // Initial apply
  apply_highlight();

  // Override grid refresh to maintain styles after any refresh
  if (!grid._iow_highlight_refresh_overridden) {
    const original_refresh = grid.refresh;
    grid.refresh = function () {
      const result = original_refresh.apply(this, arguments);
      setTimeout(apply_highlight, 100);
      return result;
    };
    grid._iow_highlight_refresh_overridden = true;
  }

  // Handle grid-row-render event for per-row styling (pagination/sorting)
  $(grid.wrapper).off("grid-row-render.iow_highlight").on("grid-row-render.iow_highlight", function (e, grid_row) {
    setTimeout(() => {
      const row = grid_row.doc;
      if (!row) return;

      // Reset
      grid_row.row.css({
        "background-color": "",
        "border-left": "",
        "font-weight": "",
        "box-shadow": ""
      });
      grid_row.row.find('.cos-badge, .edited-badge, .billed-badge').remove();

      const current_qty = flt(row.current_qty);
      const is_cos = row.is_cos_item === 1;
      const has_edited = row.has_edited_measurements === 1;
      const desc_cell = grid_row.columns.description?.$wrapper;

      // // Priority 1: COS items with current_qty > 0 (Orange)
      // if (is_cos && current_qty > 0) {
      //   grid_row.row.css({
      //     "background-color": "#fff8e1",
      //     "border-left": "5px solid #ff9800",
      //     "font-weight": "600",
      //     "box-shadow": "0 2px 4px rgba(255,152,0,0.3)"
      //   });

      //   if (desc_cell && !desc_cell.find('.cos-badge').length) {
      //     $('<span class="badge badge-warning cos-badge" style="margin-left:8px; font-size:9px; background:#ff9800; color:white;">COS</span>')
      //       .appendTo(desc_cell);
      //   }
      // }
      // Priority 2: Edited/Billed items with current_qty > 0 (Dark Green)
      if (current_qty > 0 && has_edited) {
        grid_row.row.css({
          "background-color": "#d4edda",
          "border-left": "4px solid #28a745",
          "font-weight": "600",
          "box-shadow": "0 2px 4px rgba(40,167,69,0.3)"
        });

        if (desc_cell && !desc_cell.find('.billed-badge').length) {
          $('<span class="badge badge-success billed-badge" style="margin-left:8px; font-size:9px; background:#28a745; color:white;">BILLED</span>')
            .appendTo(desc_cell);
        }
      }
      // Priority 3: Regular billed items (current_qty > 0 but not edited) - Light green
      else if (current_qty > 0) {
        grid_row.row.css({
          "background-color": "#e8f5e9",
          "border-left": "3px solid #66bb6a",
          "font-weight": "500"
        });
      }
    }, 50);
  });

  // Handle pagination clicks
  $(grid.wrapper).off("click.iow_pagination").on("click.iow_pagination", ".grid-pagination .page-link, .grid-footer .btn", () => {
    setTimeout(apply_highlight, 200);
  });

  // MutationObserver for dynamic DOM changes
  if (!window.iowHighlightObserver) {
    const observer = new MutationObserver(() => {
      setTimeout(apply_highlight, 150);
    });
    const gridBody = grid.wrapper.find('.grid-body')[0];
    if (gridBody) {
      observer.observe(gridBody, { childList: true, subtree: true });
      window.iowHighlightObserver = observer;
    }
  }

  console.log("✅ IOW Abstract highlighting applied with pagination persistence");
}


function generate_iow_abs_data(frm) {
  frm.clear_table("custom_iow_abs");

  const boq = frm.doc.custom_boq_detail || [];
  const meas = frm.doc.custom_purchase_invoice_measurement_entry || [];

  if (!boq.length) {
    frm.refresh_field("custom_iow_abs");
    return;
  }

  // Create measurement map for quick lookup
  const meas_map = {};
  meas.forEach((m) => {
    if (!m.boq_no) return;
    if (!meas_map[m.boq_no]) meas_map[m.boq_no] = [];
    meas_map[m.boq_no].push(m);
  });

  let total_current_amt = 0;
  let total_previous_amt = 0;

  // Prepare all rows first, then sort BOQ before COS
  const iow_rows = [];

  boq.forEach(function (b) {
    const mRows = meas_map[b.boq_no] || [];

    // Always include ALL BOQ items (don't skip any)
    const current_qty = mRows.reduce((sum, m) => sum + flt(m.total_qty), 0);
    const previous_qty = mRows.reduce((sum, m) => sum + flt(m.previous_bill_qty), 0);
    const cumulative_qty = current_qty + previous_qty;

    const rate = flt(b.sales_ratei);
    const current_amt = current_qty * rate;
    const previous_amt = previous_qty * rate;
    const cumulative_amt = current_amt + previous_amt;

    const gst_rate = flt(b.gsti);
    const current_gst_amt = (current_amt * gst_rate) / 100;
    const previous_gst_amt = (previous_amt * gst_rate) / 100;
    const cumulative_gst_amt = current_gst_amt + previous_gst_amt;

    const current_net_amt = current_amt + current_gst_amt;
    const previous_net_amt = previous_amt + previous_gst_amt;
    const cumulative_net_amt = current_net_amt + previous_net_amt;

    // Check if this BOQ has any EDITED measurement rows
    const has_edited_measurements = mRows.some(m =>
      m.is_edited === 1 && flt(m.total_qty) > 0
    );

    // Determine row status for color coding
    let row_status = 'unbilled'; // Default: no billing this time
    if (current_qty > 0) {
      row_status = has_edited_measurements ? 'edited' : 'billed';
    }

    // Pull type from first measurement row (or default to BOQ)
    const item_type = mRows[0]?.type || "BOQ";

    total_current_amt += current_amt;
    total_previous_amt += previous_amt;

    // Store row data for sorting
    iow_rows.push({
      boq_no: b.boq_no,
      description: b.short_specification,
      unit: b.units,
      rate: rate,
      gst: gst_rate,
      type: item_type,

      // Original BOQ values
      iow_boq_qty: flt(b.quantityi),
      iow_boq_amt: flt(b.sales_amount_basic_i),
      iow_boq_gst_amt: (flt(b.sales_amount_basic_i) * gst_rate) / 100,
      iow_boq_net_amount: flt(b.net_amounti),

      // This bill
      current_qty: current_qty,
      current_amt: current_amt,
      current_gst_amt: current_gst_amt,
      current_net_amt: current_net_amt,

      // Previous + This
      previous_qty: previous_qty,
      previous_amt: previous_amt,
      previous_gst_amt: previous_gst_amt,
      previous_net_amt: previous_net_amt,

      cumulative_qty: cumulative_qty,
      cumulative_basic_amt: cumulative_amt,
      cumulative_gst_amt: cumulative_gst_amt,
      cumulative_net_amt: cumulative_net_amt,

      // Status flags for color coding
      row_status: row_status,
      has_edited_measurements: has_edited_measurements ? 1 : 0,
      is_billed_this_time: current_qty > 0 ? 1 : 0,
      is_cos_item: item_type === "COS" ? 1 : 0
    });
  });

  // Sort: BOQ items first, then COS items at the end
  iow_rows.sort((a, b) => {
    if (a.type === "COS" && b.type !== "COS") return 1;
    if (a.type !== "COS" && b.type === "COS") return -1;
    return 0; // Keep original order within same type
  });

  // Add sorted rows to the table
  iow_rows.forEach(row_data => {
    frm.add_child("custom_iow_abs", row_data);
  });

  // UPDATE PARENT FIELDS
  frm.set_value("custom_total_net_amount", total_current_amt);
  frm.set_value("custom_previous_basic_amount", total_previous_amt);
  frm.refresh_field("custom_total_net_amount");
  frm.refresh_field("custom_previous_basic_amount");

  frm.refresh_field("custom_iow_abs");

  // Apply color coding after render
  setTimeout(() => {
    highlight_iow_abs_rows(frm);
  }, 500);

  // Recalculate totals
  setTimeout(() => {
    calculate_total_net_amount(frm);
    // auto_calculate_gst_percentages(frm); // ✅ ADD THIS LINE
  }, 100);
}


/* ==============================================================
   SALES INVOICE ITEMS – FULL POPULATION
   ============================================================== */
function update_sales_invoice_items(frm) {
  if (!frm.doc.customer) {
    frappe.msgprint(__("Please select a Customer before generating items."));
    frm.clear_table("items");
    frm.refresh_field("items");
    return;
  }

  const meas = frm.doc.custom_purchase_invoice_measurement_entry || [];

  // const edited = meas.filter((r) => r.is_edited === 1 && flt(r.total_qty) > 0);
  const edited = meas.filter((r) => r.is_edited === 1);


  frm.clear_table("items");
  if (!edited.length) {
    frm.refresh_field("items");
    return;
  }

  edited.forEach((m) => {
    const rate = flt(m.rate) || 0;
    const qty = flt(m.total_qty) || 1;
    const uom = m.uom || "Nos";
    const item_code = m.cost_family_code || "UNKNOWN";

    frm.add_child("items", {
      item_code: item_code,
      item_name: m.boq_short_name || m.descriptions || item_code,
      qty: qty,
      uom: uom,
      stock_uom: uom,
      conversion_factor: 1,
      rate: rate,
      base_rate: rate,
      amount: rate * qty,
      base_amount: rate * qty,
      do_not_fetch_price: 1,
      ignore_pricing_rule: 1,
    });
  });

  frm.refresh_field("items");

  setTimeout(() => {
    if (frm.doc.items && frm.doc.items.length > 0) {
      frm.trigger("calculate_taxes_and_totals");
    }
  }, 500);
}

/* ==============================================================
   MEASUREMENT TOTAL QTY & CUMULATIVE
   ============================================================== */

function update_total_qty_and_iow(frm, cdt, cdn, mark_edited = true) {
  const row = locals[cdt][cdn];
  if (!row) return;

  const total_qty = flt(row.nos) * flt(row.length) * flt(row.breath) * flt(row.depth);
  const has_input = flt(row.nos) > 0 || flt(row.length) > 0 || flt(row.breath) > 0 || flt(row.depth) > 0;

  frappe.model.set_value(cdt, cdn, "total_qty", total_qty);
  frappe.model.set_value(cdt, cdn, "cumulative_bill_qty", total_qty + flt(row.previous_bill_qty));

  // ONLY mark as edited if user actually entered something AND total_qty > 0
  if (mark_edited && has_input && total_qty > 0) {
    frappe.model.set_value(cdt, cdn, "is_edited", 1);
  } else if (!has_input || total_qty <= 0) {
    // Reset if user cleared all fields
    frappe.model.set_value(cdt, cdn, "is_edited", 0);
  }

  // Always refresh + highlight
  frm.refresh_field("custom_purchase_invoice_measurement_entry");
  setTimeout(() => {
    highlight_edited_measurement_rows(frm);
    generate_iow_abs_data(frm);  // This will now correctly reflect edited status
  }, 300);
}

function load_payment_details_from_latest_payment_entry(frm) {
  if (!frm.doc.custom_boq_list || !frm.doc.name) return;

  const boq = frm.doc.custom_boq_list;

  // Clear existing rows
  frm.clear_table("custom_payment_abs");

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Sales Invoice",
      filters: {
        custom_boq_list: boq,
        docstatus: 1
      },
      fields: ["name"],
      limit_page_length: 0,
    },
    callback: function (r) {
      if (!r.message || r.message.length === 0) {
        frm.refresh_field("custom_payment_abs");
        setTimeout(() => refresh_payment_abs_with_totals(frm), 600);
        return;
      }

      const invoice_names = r.message.map(inv => inv.name);

      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Payment Entry",
          filters: [
            ["Payment Entry Reference", "reference_doctype", "=", "Sales Invoice"],
            ["Payment Entry Reference", "reference_name", "in", invoice_names],
            ["docstatus", "=", 1]
          ],
          fields: ["name", "posting_date", "mode_of_payment", "reference_no", "reference_date"],
          order_by: "posting_date asc, name asc", // Stable sorting: date first, then name
          limit_page_length: 0,
        },
        callback: function (pe_response) {
          const payment_entries = pe_response.message || [];

          if (payment_entries.length === 0) {
            frm.refresh_field("custom_payment_abs");
            setTimeout(() => refresh_payment_abs_with_totals(frm), 600);
            return;
          }

          // Array to hold results in exact original order
          const results = new Array(payment_entries.length);
          let processed = 0;

          payment_entries.forEach((pe_summary, index) => {
            frappe.model.with_doc("Payment Entry", pe_summary.name, () => {
              const pe = frappe.get_doc("Payment Entry", pe_summary.name);

              const relevant_ref = pe.references.find(ref =>
                ref.reference_doctype === "Sales Invoice" &&
                invoice_names.includes(ref.reference_name)
              );

              if (relevant_ref && flt(relevant_ref.allocated_amount) > 0) {
                const allocated = flt(relevant_ref.allocated_amount);

                results[index] = {
                  date_of_payment: pe.posting_date || pe.reference_date,
                  mode_of_payment: pe.mode_of_payment || "",
                  bill_ref: pe.name,
                  cheque_no: pe.reference_no || pe.reference_date || "",
                  payment_received: allocated,
                };
              }
              // If no valid allocation, results[index] remains undefined

              processed++;

              if (processed === payment_entries.length) {
                // Filter only valid payments, preserving original sorted order
                const valid_payments = results.filter(r => r !== undefined);

                // Now add rows in strict chronological order.
                let is_first = true;
                valid_payments.forEach(payment => {
                  const row = frm.add_child("custom_payment_abs");
                  Object.assign(row, payment);
                  // First valid (i.e., earliest) payment = Mobilization Advance → will be at the top
                  row.type = is_first ? "Mobilization Advance" : "Running Bill";
                  is_first = false;
                });

                frm.refresh_field("custom_payment_abs");
                setTimeout(() => refresh_payment_abs_with_totals(frm), 600);
              }
            });
          });
        },
      });
    },
  });
}

// ==============================================================
// CUSTOM INVOICE TABLE - BILL REGISTRATION SUMMARY
// Add this code to your existing Sales Invoice client script
// ==============================================================

function highlight_edited_measurement_rows(frm) {
  const grid = frm.fields_dict["custom_purchase_invoice_measurement_entry"]?.grid;
  if (!grid) return;

  const apply_highlight = () => {
    if (!grid.grid_rows || grid.grid_rows.length === 0) return;

    grid.grid_rows.forEach((row_obj) => {
      const row = row_obj.doc;
      if (!row) return;

      // Always reset first
      row_obj.row?.css({
        "background-color": "",
        "border-left": "",
        "font-weight": "",
        "box-shadow": ""
      });
      row_obj.row?.find('.badge').remove(); // Remove old badges

      const current_qty = flt(row.total_qty);
      const is_edited = row.is_edited === 1;

      // Apply highlighting if current_qty > 0
      if (current_qty > 0 && is_edited) {
        row_obj.row.css({
          "background-color": "#fff3cd",
          "border-left": "5px solid #ffc107",
          "font-weight": "600",
          "box-shadow": "0 2px 6px rgba(255,193,7,0.3)"
        });

        // Add persistent badge
        const desc_cell = row_obj.columns.descriptions?.$wrapper || row_obj.columns.description?.$wrapper;
        if (desc_cell && !desc_cell.find('.badge').length) {
          $('<span class="badge badge-warning" style="margin-left:8px; font-size:9px; padding:2px 6px;">EDITED</span>')
            .appendTo(desc_cell);
        }
      }
    });
  };

  // Initial apply
  apply_highlight();

  // Override grid refresh to maintain styles
  if (!grid._highlight_refresh_overridden) {
    const original_refresh = grid.refresh;
    grid.refresh = function () {
      const result = original_refresh.apply(this, arguments);
      setTimeout(apply_highlight, 100);
      return result;
    };
    grid._highlight_refresh_overridden = true;
  }

  // Handle grid-row-render event for per-row styling
  $(grid.wrapper).off("grid-row-render.measurement_highlight").on("grid-row-render.measurement_highlight", function (e, grid_row) {
    setTimeout(() => {
      const row = grid_row.doc;
      if (!row) return;

      grid_row.row.css({
        "background-color": "",
        "border-left": "",
        "font-weight": "",
        "box-shadow": ""
      });
      grid_row.row.find('.badge').remove();

      const current_qty = flt(row.total_qty);
      const is_edited = row.is_edited === 1;

      if (current_qty > 0 && is_edited) {
        grid_row.row.css({
          "background-color": "#fff3cd",
          "border-left": "5px solid #ffc107",
          "font-weight": "600",
          "box-shadow": "0 2px 6px rgba(255,193,7,0.3)"
        });

        const desc_cell = grid_row.columns.descriptions?.$wrapper || grid_row.columns.description?.$wrapper;
        if (desc_cell && !desc_cell.find('.badge').length) {
          $('<span class="badge badge-warning" style="margin-left:8px; font-size:9px; padding:2px 6px;">EDITED</span>')
            .appendTo(desc_cell);
        }
      }
    }, 50);
  });

  // Handle pagination clicks
  $(grid.wrapper).off("click.measurement_pagination").on("click.measurement_pagination", ".grid-pagination .page-link, .grid-footer .btn", () => {
    setTimeout(apply_highlight, 200);
  });

  // MutationObserver for dynamic DOM changes
  if (!window.measurementHighlightObserver) {
    const observer = new MutationObserver(() => {
      setTimeout(apply_highlight, 150);
    });
    const gridBody = grid.wrapper.find('.grid-body')[0];
    if (gridBody) {
      observer.observe(gridBody, { childList: true, subtree: true });
      window.measurementHighlightObserver = observer;
    }
  }
}
function populate_invoice_table(frm) {
  frm.clear_table("custom_invoice");

  const descriptions = [
    { desc: "TOTAL VALUE OF WORKDONE", is_header: false, is_total: false },
    { desc: "SGST", is_header: false, is_total: false, indent: true },
    { desc: "CGST", is_header: false, is_total: false, indent: true },
    { desc: "IGST", is_header: false, is_total: false, indent: true },
    { desc: "TAX VALUE", is_header: false, is_total: true },
    {
      desc: "TOTAL Value of Work Executed (Including GST)",
      is_header: false,
      is_total: true,
    },
    { desc: "Other Taxes - Deductions", is_header: false, is_total: false },
    { desc: "Other Taxes - Collections", is_header: false, is_total: false },
    {
      desc: "Gross Total incl. of all Taxes",
      is_header: false,
      is_total: true,
    },
    { desc: "TOTAL BASIC DEDUCTION", is_header: false, is_total: false },
    {
      desc: "Release amount from Basic Deduction",
      is_header: false,
      is_total: false,
    },
    {
      desc: "Net Payable Amount",
      is_header: false,
      is_total: true,
      is_final: true,
    },
  ];

  descriptions.forEach((item, i) => {
    frm.add_child("custom_invoice", {
      idx: i + 1,
      description: item.desc,
      amount: 0,
    });
  });

  frm.refresh_field("custom_invoice");
}

function calculate_invoice_table(frm) {
  const abs = frm.doc.custom_purchase_invoice_general_abstract || [];
  const getCur = (sl) => flt(abs.find(r => r.sino === sl)?.current_bill || 0);
  const inv = frm.doc.custom_invoice || [];
  if (inv.length < 12) return;
  // 1. TOTAL VALUE OF WORKDONE → C or A
  const workdone_basic = getCur('C') || getCur('A');
  // 2. SGST, CGST, IGST → D1,D2,D3
  const sgst = getCur('D1');
  const cgst = getCur('D2');
  const igst = getCur('D3');
  const total_tax = getCur('D');
  // 3. TOTAL VALUE INCLUDING GST → E
  const total_with_gst = getCur('E');
  // 4. Other Taxes - Deductions → F (absolute since negative)
  const deductions = Math.abs(getCur('F'));
  // 5. Other Taxes - Collections → G
  const collections = getCur('G');
  // 6. Gross Total → H
  const gross_total = getCur('H');
  // 7. Total Basic Deductions → K (absolute)
  const basic_deductions = Math.abs(getCur('K'));
  // 8. Total Release → L
  const release = getCur('L');
  // 9. Net Payable → N
  const net_payable = getCur('N');
  // Assign to Invoice table
  inv[0].amount = workdone_basic; // 1. TOTAL VALUE OF WORKDONE
  inv[1].amount = sgst; // 2. SGST
  inv[2].amount = cgst; // 3. CGST
  inv[3].amount = igst; // 4. IGST
  inv[4].amount = total_tax; // 5. TAX VALUE
  inv[5].amount = total_with_gst || workdone_basic + total_tax; // 6. TOTAL WITH GST
  inv[6].amount = deductions; // 7. Other Taxes - Deductions (TDS etc.)
  inv[7].amount = collections; // 8. Other Taxes - Collections (TCS)
  inv[8].amount = gross_total || total_with_gst + deductions + collections; // 9. Gross Total
  inv[9].amount = -basic_deductions; // 10. TOTAL BASIC DEDUCTION
  inv[10].amount = release; // 11. Release Amount
  inv[11].amount = net_payable || gross_total + basic_deductions + release; // 12. NET PAYABLE
  // Format & refresh
  frm.refresh_field("custom_invoice");

  setTimeout(() => update_discount_and_grand_total(frm), 300); // ← ADD THIS LINE

  // Optional: Highlight final amount
  setTimeout(() => {
    const final_row = frm.get_field("custom_invoice").grid.grid_rows[11];
    if (final_row) {
      final_row.row.css({
        "background-color": "#d4edda",
        "border-left": "5px solid #28a745",
        "font-weight": "bold",
      });
    }
  }, 300);
}

function populate_previous_bill_in_payment_abstract(frm) {
  if (!frm.doc.custom_boq_list) return;

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Sales Invoice",
      filters: {
        custom_boq_list: frm.doc.custom_boq_list,
        docstatus: 1,
        name: ["!=", frm.doc.name || ""],
      },
      fields: ["name"],
      order_by: "posting_date asc",
      limit_page_length: 100
    },
    callback: function (r) {
      const prev_invoices = (r.message || []).map(x => x.name);

      if (prev_invoices.length === 0) {
        // No previous bills → clear previous values but PROTECT HEADERS
        frm.doc.custom_purchase_invoice_general_abstract?.forEach(row => {
          if (row.sino !== "") {  // ← THIS IS THE KEY LINE
            frappe.model.set_value(row.doctype, row.name, "previous_bill", 0);
            frappe.model.set_value(row.doctype, row.name, "total_value_upto_this_bill", flt(row.current_bill));
          }
        });
        frm.refresh_field("custom_purchase_invoice_general_abstract");
        calculate_groups(frm);
        calculate_total_net_amount(frm);
        calculate_invoice_table(frm);
        return;
      }

      const prev_totals = {};
      let loaded = 0;

      prev_invoices.forEach(inv_name => {
        frappe.model.with_doc("Sales Invoice", inv_name, () => {
          const doc = frappe.get_doc("Sales Invoice", inv_name);
          const rows = doc.custom_purchase_invoice_general_abstract || [];

          rows.forEach(row => {
            if (row.sino && row.sino !== "") {  // ← NEVER copy into header rows
              if (!prev_totals[row.sino]) prev_totals[row.sino] = 0;
              prev_totals[row.sino] += flt(row.current_bill || 0);
            }
          });

          loaded++;
          if (loaded === prev_invoices.length) {
            frm.doc.custom_purchase_invoice_general_abstract.forEach(row => {
              if (row.sino && row.sino !== "") {  // ← Only update real data rows
                const prev = flt(prev_totals[row.sino] || 0);
                const cur = flt(row.current_bill || 0);
                frappe.model.set_value(row.doctype, row.name, "previous_bill", prev);
                frappe.model.set_value(row.doctype, row.name, "total_value_upto_this_bill", prev + cur);
              }
            });

            frm.refresh_field("custom_purchase_invoice_general_abstract");
            calculate_groups(frm);
            calculate_total_net_amount(frm);
            calculate_invoice_table(frm);
            frappe.show_alert("Previous bill values loaded correctly (headers protected)", 5);
          }
        });
      });
    }
  });

  setTimeout(() => style_general_abstract_headers(frm), 600);
}


// ==============================================================
// REORDER MEASUREMENT TABLE: BOQ First → Then COS at Bottom + Separator
// ==============================================================
function reorder_measurement_table_with_cos_at_bottom(frm) {
  setTimeout(() => {
    const grid = frm.get_field("custom_purchase_invoice_measurement_entry").grid;
    if (!grid || !frm.doc.custom_purchase_invoice_measurement_entry?.length) return;

    // Get current rows
    const rows = frm.doc.custom_purchase_invoice_measurement_entry;

    // Separate BOQ and COS
    const boq_rows = rows.filter(r => r.type !== "COS");
    const cos_rows = rows.filter(r => r.type === "COS");

    // Clear and re-add in correct order: BOQ → Separator → COS
    frm.clear_table("custom_purchase_invoice_measurement_entry");

    // Helper to add row
    const add_row = (r) => {
      const new_row = frm.add_child("custom_purchase_invoice_measurement_entry");
      Object.keys(r).forEach(key => {
        if (key !== "name" && key !== "doctype" && key !== "parent") {
          new_row[key] = r[key];
        }
      });
    };

    // Add all BOQ rows first
    boq_rows.forEach(add_row);

    // Add visual separator (only if there are COS items)
    if (cos_rows.length > 0) {
      const separator = frm.add_child("custom_purchase_invoice_measurement_entry");
      separator.descriptions = "──────────────────────────────────────────";
      separator.boq_no = "=== CHANGE OF SCOPE (COS) ITEMS BELOW ===";
      separator.uom = "───";
      separator.type = "COS";
      Object.keys(separator).forEach(field => {
        if (["qty", "rate", "total_qty", "nos", "length", "breath", "depth", "previous_bill_qty", "cumulative_bill_qty"].includes(field)) {
          separator[field] = "──────────────────────────────────────────"
        }
      });
    }

    // Add all COS rows at the bottom
    cos_rows.forEach(add_row);

    frm.refresh_field("custom_purchase_invoice_measurement_entry");

    // Apply styling: Highlight COS rows + make separator bold/red
    setTimeout(() => {
      grid.grid_rows.forEach(row_obj => {
        const row = row_obj.doc;
        if (!row) return;

        // Reset
        row_obj.row.css({
          "background-color": "", "color": "", "font-weight": "", "border-top": ""
        });

        if (row.type === "COS") {
          row_obj.row.css({
            "background-color": "#fff8e1",
            "border-left": "5px solid #ff9800",
            "font-weight": "600"
          });
          const desc_cell = row_obj.columns.descriptions?.$wrapper;
          if (desc_cell && !desc_cell.find('.cos-badge').length) {
            $('<span class="badge badge-warning cos-badge" style="margin-left:8px; background:#ff9800; color:white;">COS</span>')
              .appendTo(desc_cell);
          }
        }

        if (row.type === "Separator") {
          row_obj.row.css({
            "background-color": "#ffe0b2",
            "color": "#e65100",
            "font-weight": "bold",
            "border-top": "3px double #ff9800",
            "border-bottom": "3px double #ff9800",
            "text-align": "center"
          });
          // Disable editing on separator
          row_obj.columns.descriptions.df.read_only = 1;
        }
      });
    }, 500);

    // Re-apply edited highlights on top of COS styling
    highlight_edited_measurement_rows(frm);
  }, 600);
}


// ==============================================================
// LOAD PREVIOUS BILLED QUANTITIES INTO MEASUREMENT TABLE
// ==============================================================
function load_previous_bill_quantities(frm) {
  if (!frm.doc.custom_boq_list || frm.doc.custom_purchase_invoice_measurement_entry?.length === 0) {
    return;
  }

  const boq = frm.doc.custom_boq_list;

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Sales Invoice",
      filters: {
        custom_boq_list: boq,
        docstatus: 1,
        name: ["!=", frm.doc.name || ""]
      },
      fields: ["name"],
      order_by: "posting_date asc",
      limit_page_length: 100
    },
    callback: function (r) {
      const prev_invoices = (r.message || []).map(x => x.name);
      if (prev_invoices.length === 0) {
        // No previous bills → previous_qty = 0
        frm.doc.custom_purchase_invoice_measurement_entry.forEach(row => {
          frappe.model.set_value(row.doctype, row.name, "previous_bill_qty", 0);
          frappe.model.set_value(row.doctype, row.name, "cumulative_bill_qty", flt(row.total_qty));
        });
        frm.refresh_field("custom_purchase_invoice_measurement_entry");
        return;
      }

      const prev_qty_map = {}; // boq_no → total previous qty

      let loaded = 0;
      const total = prev_invoices.length;

      prev_invoices.forEach(inv_name => {
        frappe.model.with_doc("Sales Invoice", inv_name, () => {
          const doc = frappe.get_doc("Sales Invoice", inv_name);
          const meas_rows = doc.custom_purchase_invoice_measurement_entry || [];

          meas_rows.forEach(m => {
            if (!m.boq_no) return;
            if (!prev_qty_map[m.boq_no]) prev_qty_map[m.boq_no] = 0;
            prev_qty_map[m.boq_no] += flt(m.total_qty || 0);
          });

          loaded++;
          if (loaded === total) {
            // All previous invoices processed → update current form
            frm.doc.custom_purchase_invoice_measurement_entry.forEach(row => {
              const prev = flt(prev_qty_map[row.boq_no] || 0);
              frappe.model.set_value(row.doctype, row.name, "previous_bill_qty", prev);
              frappe.model.set_value(row.doctype, row.name, "cumulative_bill_qty", prev + flt(row.total_qty));
            });

            frm.refresh_field("custom_purchase_invoice_measurement_entry");
            highlight_edited_measurement_rows(frm);

            frappe.show_alert({
              message: `Previous billed quantities loaded from ${prev_invoices.length} prior RA Bill(s)`,
              indicator: "green"
            }, 6);
          }
        });
      });
    }
  });
}