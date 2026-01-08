// Copyright (c) 2025, tridots and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["JCR"] = {
  filters: [
    {
      label: " Project Code",
      fieldname: "project_code",
      fieldtype: "Link",
      options: "Project ACE",
      width: 200,
    },
  ],
};
