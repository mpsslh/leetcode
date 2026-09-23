public class Solution {
    public int[] PlusOne(int[] digits) {
        //get size of array, to get last digit

        //increment
        //check carry over
        //repeat
        int pos = digits.Length-1;
        int carry = 1;
        while(pos>=0 && carry == 1){
            if(digits[pos] == 9)
            {
                digits[pos] = 0;
            }
            else{
                //check if need new array to be assigned
                digits[pos]++;
                carry = 0;
            }
            pos--;
        }
        //"99" scenarios, increase size and add 1 as remaining are defaulted to 0
        if(carry == 1){
                int[] newDigits = new int[digits.Length + 1];
                newDigits[0] = 1; // set the leading 1
                return newDigits;
        }
        return digits;
    }
}