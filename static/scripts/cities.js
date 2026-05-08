var state_arr = new Array("Tamil Nadu", "Andhra Pradesh", "Karnataka", "Maharashtra", "Punjab", "Haryana", "Uttar Pradesh", "West Bengal", "Gujarat", "Rajasthan", "Madhya Pradesh", "Bihar", "Odisha", "Telangana", "Kerala", "Assam");

var s_a = new Array();
s_a[0]="";
s_a[1]=" Chennai | Coimbatore | Madurai | Ramanathapuram | Salem ";
s_a[2]=" Hyderabad | Vijayawada | Visakhapatnam | Guntur | Tirupati ";
s_a[3]=" Bangalore | Mysore | Hubli | Mangalore | Belgaum ";
s_a[4]=" Mumbai | Pune | Nagpur | Nashik | Aurangabad ";
s_a[5]=" Ludhiana | Amritsar | Jalandhar | Patiala | Bathinda ";
s_a[6]=" Gurgaon | Faridabad | Ambala | Karnal | Hisar ";
s_a[7]=" Lucknow | Kanpur | Agra | Varanasi | Prayagraj ";
s_a[8]=" Kolkata | Howrah | Durgapur | Asansol | Siliguri ";
s_a[9]=" Ahmedabad | Surat | Vadodara | Rajkot | Gandhinagar ";
s_a[10]=" Jaipur | Jodhpur | Udaipur | Kota | Ajmer ";
s_a[11]=" Bhopal | Indore | Gwalior | Jabalpur | Ujjain ";
s_a[12]=" Patna | Gaya | Bhagalpur | Muzaffarpur | Darbhanga ";
s_a[13]=" Bhubaneswar | Cuttack | Rourkela | Berhampur | Sambalpur ";
s_a[14]=" Hyderabad | Warangal | Nizamabad | Karimnagar | Khammam ";
s_a[15]=" Thiruvananthapuram | Kochi | Kozhikode | Thrissur | Kollam ";
s_a[16]=" Guwahati | Silchar | Dibrugarh | Jorhat | Tezpur ";

function print_state(state_id){
	// given the id of the <select> tag as function argument, it inserts <option> tags
	var option_str = document.getElementById(state_id);
	option_str.length=0;
	option_str.options[0] = new Option('Select State','');
	option_str.selectedIndex = 0;
	for (var i=0; i<state_arr.length; i++) {
		option_str.options[option_str.length] = new Option(state_arr[i],state_arr[i]);
	}
}

function print_city(city_id, city_index){
	var option_str = document.getElementById(city_id);
	option_str.length=0;	// Fixed by Julian Woods
	option_str.options[0] = new Option('Select City','');
	option_str.selectedIndex = 0;
	var city_arr = s_a[city_index].split("|");
	for (var i=0; i<city_arr.length; i++) {
		option_str.options[option_str.length] = new Option(city_arr[i],city_arr[i]);
	}
}
