frappe.ui.form.on('Cost Center', {
    refresh: function (frm) {
        frm.set_query('custom_job_code', function() {
            return {
                filters: {
                    status_warehouse: 'Authorized'
                }
            };
        });
    }
});
  