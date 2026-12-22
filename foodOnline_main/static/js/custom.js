document.addEventListener('DOMContentLoaded', function () {
    const addressInput = document.getElementById('id_address');
    if (!addressInput) return; // base.html is on every page, so skip pages without this field

    // find a form field by its Django field name (tries id first, then the name attribute)
    function getField(...names) {
        for (const n of names) {
            const el = document.getElementById('id_' + n) || document.querySelector('[name="' + n + '"]');
            if (el) return el;
        }
        return null;
    }

    const fields = {
        country: getField('country'),
        state: getField('state'),
        city: getField('city'),
        pin: getField('pin_Code', 'pincode', 'postal_code'),
        lat: getField('latitude'),
        lng: getField('longitude'),
    };

    // always overwrite, so an old value never stays behind
    function setVal(el, value) {
        if (el) el.value = value || '';
    }

    // dropdown list shown under the address input
    const list = document.createElement('ul');
    Object.assign(list.style, {
        position: 'absolute', left: 0, right: 0, zIndex: 1000, margin: 0,
        padding: 0, listStyle: 'none', background: '#fff',
        border: '1px solid #ddd', cursor: 'pointer', display: 'none',
    });
    addressInput.parentElement.style.position = 'relative';
    addressInput.insertAdjacentElement('afterend', list);
    addressInput.setAttribute('autocomplete', 'off');

    let timer;
    let controller;
    const cache = {};

    function render(results) {
        list.innerHTML = '';
        results.forEach(function (f) {
            const p = f.properties;

            // When the result IS a city (e.g. "Mumbai"), Photon has no separate city field,
            // so the place name itself is the city.
            const isCity = p.type === 'city' || ['city', 'town', 'village'].includes(p.osm_value);
            const city = isCity ? p.name : (p.city || p.district || p.county || '');

            // City, district, state results cover many pin codes, so don't guess one.
            const isCoarse = isCity || ['district', 'county', 'state', 'country'].includes(p.type);

            // remove duplicates like "Mumbai, Mumbai, Maharashtra"
            const label = [...new Set(
                [p.name, p.street, city, p.state, p.postcode].filter(Boolean)
            )].join(', ');

            const lat = f.geometry.coordinates[1].toFixed(6);
            const lng = f.geometry.coordinates[0].toFixed(6);

            const li = document.createElement('li');
            li.textContent = label;
            li.style.padding = '8px 12px';
            li.addEventListener('click', async function () {
                addressInput.value = label;
                list.style.display = 'none';

                setVal(fields.country, p.country);
                setVal(fields.state, p.state);
                setVal(fields.city, city);
                setVal(fields.pin, p.postcode);
                setVal(fields.lat, lat);
                setVal(fields.lng, lng);

                // Specific places often have no pin code in Photon, so ask Nominatim.
                // Only runs once per selection, not while typing.
                if (!p.postcode && !isCoarse) {
                    try {
                        const r = await fetch(
                            'https://nominatim.openstreetmap.org/reverse?format=jsonv2'
                            + '&addressdetails=1&zoom=18&accept-language=en'
                            + '&lat=' + lat + '&lon=' + lng
                        );
                        const d = await r.json();
                        const a = d.address || {};
                        setVal(fields.pin, a.postcode);
                        if (!city) {
                            setVal(fields.city, a.city || a.town || a.village || a.suburb);
                        }
                    } catch (e) { /* leave empty so the user can type it */ }
                }
            });
            list.appendChild(li);
        });
        list.style.display = results.length ? 'block' : 'none';
    }

    addressInput.addEventListener('input', function () {
        clearTimeout(timer);
        const q = addressInput.value.trim();
        if (q.length < 3) { list.style.display = 'none'; return; }

        // repeated or backspaced queries show instantly
        if (cache[q]) { render(cache[q]); return; }

        timer = setTimeout(async function () {
            if (controller) controller.abort(); // cancel the previous slow request
            controller = new AbortController();

            // bbox limits the search to India
            const url = 'https://photon.komoot.io/api/?lang=en&limit=10'
                + '&bbox=68.1,6.7,97.4,35.5&q=' + encodeURIComponent(q);

            try {
                const res = await fetch(url, { signal: controller.signal });
                const data = await res.json();
                const results = data.features
                    .filter(f => f.properties.countrycode === 'IN')
                    .slice(0, 5);
                cache[q] = results;
                render(results);
            } catch (err) {
                if (err.name !== 'AbortError') console.error('Address search failed:', err);
            }
        }, 200);
    });

    // close the dropdown when clicking anywhere else
    document.addEventListener('click', function (e) {
        if (e.target !== addressInput) list.style.display = 'none';
    });
});


$(document).ready(function(){
    // add to cart
    $('.add_to_cart').on('click', function(e){
        e.preventDefault();
        
        food_id = $(this).attr('data-id');
        url = $(this).attr('data-url');

        data = {
            food_id : food_id,
        }
        $.ajax({
            type: 'GET',
            url: url,
            data: data,
            success: function(response){
                console.log(response);
                if(response.status=='login_required'){
                    swal(response.message,'','info').then(function(){
                        window.location = '/login';
                    })
                }
                else if(response.status == 'failed'){
                    swal(response.message,'','error')
                }
                else{
                    $('#cart_counter').html(response.cart_counter['cart_count']);
                    $('#qty-'+food_id).html(response.qty);

                    // subtotal, tax and grand total 
                    applyCartAmounts(
                        response.cart_amount['subtotal'],
                        response.cart_amount['tax_dict'],
                        response.cart_amount['grand_total'],
                    )
                }
            }
        })
    })

    // place the cart item quantity on load
    $('.item_qty').each(function(){
        let the_id = $(this).attr('id')
        let qty = $(this).attr('data-qty')
        $(`#`+the_id).html(qty)
    })


    // decrease cart
    $('.decrease_cart').on('click', function(e){
        e.preventDefault();
        
        food_id = $(this).attr('data-id');
        url = $(this).attr('data-url');
        cart_id = $(this).attr('id');


        data = {
            food_id : food_id,
        }
        $.ajax({
            type: 'GET',
            url: url,
            data: data,
            success: function(response){
                console.log(response);
                if(response.status=='login_required'){
                    swal(response.message,'','info').then(function(){
                        window.location = '/login';
                    })
                }
                else if(response.status=='failed'){
                    swal(response.message,'','error')
                }
                else{
                    $('#cart_counter').html(response.cart_counter['cart_count']);
                    $('#qty-'+food_id).html(response.qty);

                    applyCartAmounts(
                        response.cart_amount['subtotal'],
                        response.cart_amount['tax_dict'],
                        response.cart_amount['grand_total'],
                    )

                    if(window.location.pathname == '/cart/'){
                        removeCartItem(response.qty, cart_id)
                        checkEmptyCart();
                    }
                    
                }
            }
        })
    })


    // delete cart item
    $('.delete_cart').on('click', function(e){
        e.preventDefault();
        
        cart_id = $(this).attr('data-id');
        url = $(this).attr('data-url');


        $.ajax({
            type: 'GET',
            url: url,
            success: function(response){
                console.log(response);
                if(response.status=='failed'){
                    swal(response.message,'','error')
                }
                else{
                    $('#cart_counter').html(response.cart_counter['cart_count']);
                    swal(response.status, response.message, "success")


                    applyCartAmounts(
                        response.cart_amount['subtotal'],
                        response.cart_amount['tax_dict'],
                        response.cart_amount['grand_total'],
                    )  
                    
                    removeCartItem(0, cart_id);
                    checkEmptyCart();
                }
            }
        })
    })
    // delete the cart element if the qty is zero
    function removeCartItem(cartItemQty, cart_id){
            if(cartItemQty<=0){
            // remove the cart item element
            document.getElementById("cart-item-"+cart_id).remove()
        }
    }

    function checkEmptyCart(){
        let cart_counter = document.getElementById('cart_counter').innerHTML
        if(cart_counter == 0 ){
            document.getElementById("empty-cart").style.display = "block";
        }
    }


    // apply cart amounts
    function applyCartAmounts(subtotal, tax_dict, grand_total){
        if(window.location.pathname == '/cart/'){
            $('#subtotal').html(subtotal)
            $('#grand_total').html(grand_total)

            for(key1 in tax_dict){
                for(key2 in tax_dict[key1]){
                    $('#tax-'+key1).html(tax_dict[key1][key2])
                }
            }
        }
    }

    // add opening hour
    $('.add_hour').on('click',function(e){
        e.preventDefault();
        let day = document.getElementById('id_day').value
        let from_hour = document.getElementById('id_from_hour').value
        let to_hour = document.getElementById('id_to_hour').value
        let is_closed = document.getElementById('id_is_closed').checked
        let csrf_token = $('input[name=csrfmiddlewaretoken]').val()
        let url = document.getElementById('add_hour_url').value

        console.log(day, from_hour, to_hour, is_closed, csrf_token);
        if(is_closed){
            is_closed = 'True'
            condition = "day != ''"
        }
        else{
            is_closed = 'False'
            condition = "day != '' && from_hour != '' && to_hour !=''"
        }
        if(eval(condition)){
            $.ajax({
                type:'POST',
                url:url,
                data :{
                    'day' : day,
                    'from_hour' : from_hour,
                    'to_hour' : to_hour,
                    'is_closed' : is_closed,
                    'csrfmiddlewaretoken' : csrf_token,
                },
                success: function(response){
                    if(response.status == 'success'){
                        if(response.is_closed == 'Closed'){
                            html = '<tr id="hour-'+response.id+'"><td><b>'+response.day+'</b></td><td>Closed</td><td><a href="#" class="remove_hour" data-url="/vendor/opening-hours/remove/'+response.id+'/">Remove</a></td></tr>';
                        }
                        else{
                            html = '<tr id="hour-'+response.id+'"><td><b>'+response.day+'</b></td><td>'+response.from_hour+' - '+response.to_hour+'</td><td><a href="#" class="remove_hour" data-url="/vendor/opening-hours/remove/'+response.id+'/">Remove</a></td></tr>';
                        }                        
                        $(".opening_hours").append(html)
                        document.getElementById("opening_hours").reset();
                    }
                    else{
                        swal(response.message,'',"error");
                    }
                }
            })
        }
        else{
            swal('Please fill all fields','','info');
        }
    });

    // remove opening hours


    $(document).on('click','.remove_hour', function(e){
        e.preventDefault();
        url = $(this).attr('data-url');
        
        $.ajax({
            type: 'GET',
            url: url,
            success: function(response){
                if(response.status == 'success'){
                    document.getElementById('hour-'+response.id).remove()
                }
            }
        })
    })
})