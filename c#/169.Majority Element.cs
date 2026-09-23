public class Solution {
    public int MajorityElement(int[] nums) {
        Dictionary<int,int> numsCount = new();
        //count and store

        foreach(var n in nums){
            if(numsCount.ContainsKey(n))
            {
                numsCount[n] ++;
            }
            else{
                numsCount[n] = 1;
            }
        }
        int biggest = numsCount.Values.Max();
        
        return numsCount.First(k => k.Value == biggest).Key;
    }
}